from decimal import Decimal

from django.conf import settings

from .models import Cart


def get_cart(request):
    """Return the cart tied to the current session, creating the session if needed."""
    if not request.session.session_key:
        request.session.create()
    return Cart.for_session(request.session.session_key)


def delivery_fee(subtotal):
    if subtotal <= 0:
        return Decimal("0.00")
    if subtotal >= Decimal(settings.STORE_FREE_DELIVERY_FROM):
        return Decimal("0.00")
    return Decimal(settings.STORE_DELIVERY_FEE)


def storefront(request):
    """Cart summary available in every template."""
    cart = get_cart(request)
    count = cart.count
    return {
        "cart_count": count,
        "cart_subtotal": cart.subtotal,
        "free_delivery_from": settings.STORE_FREE_DELIVERY_FROM,
        "delivery_fee_amount": settings.STORE_DELIVERY_FEE,
        "store_name": settings.STORE_NAME,
        "nav_categories": None,
    }
