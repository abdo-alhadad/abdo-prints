"""Throttling for the order lookup page.

Order numbers and mobile numbers can be guessed, so every try is written down
and the page stops answering once a browser or an IP has had too many tries in
a short window. The counts live in the database, not in memory, so they hold
across the site's web workers and survive a reload.
"""

from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import LookupAttempt

ORDER_PREFIX = "order:"
PRUNE_AFTER = timedelta(days=1)


def client_keys(request):
    """What a try is counted against: this browser session and this IP."""
    if not request.session.session_key:
        request.session.create()
    session_key = f"session:{request.session.session_key}"
    ip = (request.META.get("REMOTE_ADDR") or "").strip()
    return session_key, (f"ip:{ip}" if ip else None)


def _since(minutes):
    return timezone.now() - timedelta(minutes=minutes)


def _attempts(key, since):
    return LookupAttempt.objects.filter(key=key, created_at__gte=since).count()


def block_reason(request):
    """None when the lookup may go ahead, otherwise how many minutes to wait.

    The IP limit is looser than the browser one: in Egypt plenty of phones share
    one public address, so a tight IP limit would lock out innocent customers.
    """
    session_key, ip_key = client_keys(request)
    window = _since(settings.STORE_LOOKUP_WINDOW_MINUTES)
    if _attempts(session_key, window) >= settings.STORE_LOOKUP_ATTEMPTS_PER_WINDOW:
        return settings.STORE_LOOKUP_WINDOW_MINUTES
    if ip_key and _attempts(ip_key, window) >= settings.STORE_LOOKUP_IP_ATTEMPTS_PER_WINDOW:
        return settings.STORE_LOOKUP_WINDOW_MINUTES
    return None


def order_lock_minutes(order_number):
    """How long this order number is resting after repeated wrong numbers, or 0."""
    number = (order_number or "").strip().upper()
    if not number:
        return 0
    failures = LookupAttempt.objects.filter(
        key=f"{ORDER_PREFIX}{number}",
        kind=LookupAttempt.Kind.FAILED,
        created_at__gte=_since(settings.STORE_LOOKUP_ORDER_LOCK_MINUTES),
    ).count()
    if failures >= settings.STORE_LOOKUP_ORDER_FAILURES:
        return settings.STORE_LOOKUP_ORDER_LOCK_MINUTES
    return 0


def record_attempt(request, kind, order_number=""):
    """Write the try down against the browser, the IP and the order number."""
    session_key, ip_key = client_keys(request)
    keys = [session_key] + ([ip_key] if ip_key else [])
    number = (order_number or "").strip().upper()
    if number:
        keys.append(f"{ORDER_PREFIX}{number}")
    LookupAttempt.objects.bulk_create([LookupAttempt(key=key, kind=kind) for key in keys])
    LookupAttempt.objects.filter(created_at__lt=timezone.now() - PRUNE_AFTER).delete()
