"""Checkout, the order confirmation and the order lookup page."""

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache

from ..cart_session import cart_for_request
from ..forms import CheckoutForm, normalise_phone
from ..lookup_guard import block_reason, order_lock_minutes, record_attempt
from ..models import Order, OrderItem
from ..pricing import cart_totals

OWN_ORDERS = "own_orders"
LOOKUP_PENDING = "lookup_pending"
LOOKUP_SHOWN = "lookup_shown"
LOOKUP_MINUTES = 10
OWN_ORDERS_KEPT = 10


def _take_stock(line):
    """Take a line's quantity off the print or the set behind it."""
    item = line.product if line.product_id else line.poster_set
    item.stock = max(item.stock - line.quantity, 0)
    item.save(update_fields=["stock"])


def _remember_order(request, order):
    """Remember this browser placed the order, so it may open the page for it."""
    numbers = [n for n in request.session.get(OWN_ORDERS, []) if n != order.number]
    request.session[OWN_ORDERS] = (numbers + [order.number])[-OWN_ORDERS_KEPT:]


def _stock_problems(cart):
    """Lines the store cannot fill any more: sold out, or not enough left."""
    problems = []
    for line in cart.items:
        stock = line.product.stock if line.product_id else line.poster_set.stock
        if line.quantity <= stock:
            continue
        if stock <= 0:
            problems.append(f"{line.title} has just sold out. Take it out of your bag to continue.")
        else:
            problems.append(
                f"Only {stock} left of {line.title}. Lower the quantity in your bag to continue."
            )
    return problems


def checkout(request):
    cart = cart_for_request(request)
    if cart.is_empty:
        messages.info(request, "Your bag is empty, so there is nothing to check out yet.")
        return redirect("store:cart")

    totals = cart_totals(cart)
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            problems = _stock_problems(cart)
            for problem in problems:
                form.add_error(None, problem)
            if not problems:
                with transaction.atomic():
                    order = form.save(commit=False)
                    order.subtotal = totals["subtotal"]
                    order.delivery_fee = totals["delivery"]
                    order.total = totals["total"]
                    order.save()
                    for line in cart.items:
                        OrderItem.objects.create(
                            order=order,
                            product=line.product,
                            poster_set=line.poster_set,
                            name=line.title,
                            size=line.size_label,
                            price=line.unit_price,
                            quantity=line.quantity,
                        )
                        _take_stock(line)
                    cart.cart_items.all().delete()
                _remember_order(request, order)
                return redirect("store:order_success", number=order.number)
    else:
        form = CheckoutForm()

    return render(request, "store/checkout.html", {"form": form, "cart": cart, **totals})


@never_cache
def order_success(request, number):
    """The page for a just-placed order: only the browser that placed it may open it."""
    order = get_object_or_404(Order.objects.prefetch_related("items"), number=number)
    if order.number not in request.session.get(OWN_ORDERS, []):
        messages.info(
            request,
            "To open an order, look it up with its number and the mobile number you ordered with.",
        )
        return redirect("store:order_lookup")

    first_name = order.full_name.split()[0] if order.full_name else "friend"
    response = render(request, "store/order_success.html", {"order": order, "first_name": first_name})
    response["Cache-Control"] = "no-store"
    return response


def _start_challenge(request, key, order_pk):
    request.session[key] = {"order": order_pk, "at": timezone.now().timestamp()}


def _live_challenge(request, key):
    """The order id in a challenge that is still inside its ten minutes, else None."""
    data = request.session.get(key)
    if not data:
        return None
    if timezone.now().timestamp() - data.get("at", 0) > LOOKUP_MINUTES * 60:
        request.session.pop(key, None)
        return None
    return data.get("order")


def _mask_name(name):
    """The first name, and only the first letter of the rest."""
    parts = (name or "").split()
    if not parts:
        return "—"
    if len(parts) == 1:
        return parts[0]
    return f"{parts[0]} {parts[-1][0]}."


def _mask_phone(phone):
    """The first three and last two digits of the number, the rest hidden."""
    digits = normalise_phone(phone) or phone or ""
    if len(digits) < 6:
        return "•" * len(digits)
    return f"{digits[:3]}{'•' * (len(digits) - 5)}{digits[-2:]}"


@never_cache
def order_lookup(request):
    """Find an order in two steps: the number and phone first, the details after.

    The first step answers with a masked card only, so a lucky guess of a pair
    still shows no name, address or phone. Every try is throttled.
    """
    if request.GET.get("new"):
        request.session.pop(LOOKUP_PENDING, None)
        request.session.pop(LOOKUP_SHOWN, None)
        return redirect("store:order_lookup")

    error = ""
    status = 200
    retry_after = None
    number = ""
    phone = ""

    if request.method == "POST":
        number = request.POST.get("number", "").strip()
        phone = request.POST.get("phone", "").strip()
        request.session.pop(LOOKUP_PENDING, None)
        request.session.pop(LOOKUP_SHOWN, None)
        wait = block_reason(request)
        if wait:
            status = 429
            retry_after = wait * 60
            error = f"Too many tries. Wait {wait} minutes and try again."
        elif not (number and phone):
            error = "Type the order number and the mobile number you ordered with."
        else:
            match = Order.objects.filter(number__iexact=number).first()
            entered = normalise_phone(phone)
            if match and entered and entered == normalise_phone(match.phone):
                record_attempt(request, "success", number)
                _start_challenge(request, LOOKUP_PENDING, match.pk)
                return redirect("store:order_lookup")
            record_attempt(request, "failed", number)
            wait = order_lock_minutes(number)
            if wait:
                status = 429
                retry_after = wait * 60
                error = f"Too many tries. Wait {wait} minutes and try again."
            else:
                error = "No order matches that number and mobile number."

    stage = "form"
    order = None
    shown_pk = _live_challenge(request, LOOKUP_SHOWN)
    if not error and shown_pk:
        order = Order.objects.prefetch_related("items").filter(pk=shown_pk).first()
        if order:
            stage = "details"

    if stage == "form" and not error:
        pending_pk = _live_challenge(request, LOOKUP_PENDING)
        if pending_pk:
            order = Order.objects.filter(pk=pending_pk).first()
            if order:
                stage = "confirm"

    context = {
        "stage": stage,
        "order": order,
        "error": error,
        "number": number,
        "phone": phone,
    }
    if stage == "confirm":
        context["masked_name"] = _mask_name(order.full_name)
        context["masked_phone"] = _mask_phone(order.phone)

    response = render(request, "store/order_lookup.html", context, status=status)
    response["Cache-Control"] = "no-store"
    if retry_after:
        response["Retry-After"] = str(retry_after)
    return response


@never_cache
def order_lookup_verify(request):
    """The second step: the visitor confirms the masked order is theirs."""
    if request.method != "POST":
        return redirect("store:order_lookup")

    pending_pk = _live_challenge(request, LOOKUP_PENDING)
    if not pending_pk:
        messages.info(request, "That lookup timed out. Enter the order number and mobile number again.")
        return redirect("store:order_lookup")

    _start_challenge(request, LOOKUP_SHOWN, pending_pk)
    request.session.pop(LOOKUP_PENDING, None)
    return redirect("store:order_lookup")
