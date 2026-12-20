"""The bag: its page and the four things you can do to a line."""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..cart_session import cart_for_request
from ..models import Product
from ..pricing import cart_totals

MAX_PER_LINE = 10


def cart_detail(request):
    cart = cart_for_request(request)
    return render(request, "store/cart.html", {"cart": cart, **cart_totals(cart)})


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if not product.in_stock:
        messages.error(request, f"{product.name} is sold out right now.")
        return redirect(product.get_absolute_url())

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, min(quantity, MAX_PER_LINE))

    cart = cart_for_request(request)
    line, _ = cart.cart_items.get_or_create(product=product, defaults={"quantity": 0})
    line.quantity = min(line.quantity + quantity, product.stock, MAX_PER_LINE)
    line.save()

    messages.success(request, f"{product.name} added to your cart.")
    if request.POST.get("buy_now"):
        return redirect("store:checkout")
    return redirect(request.POST.get("next") or "store:cart")


@require_POST
def cart_update(request, item_id):
    cart = cart_for_request(request)
    line = get_object_or_404(cart.cart_items, pk=item_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    if quantity <= 0:
        line.delete()
        messages.info(request, "Item removed from your cart.")
    else:
        line.quantity = min(quantity, MAX_PER_LINE)
        line.save()
    return redirect("store:cart")


@require_POST
def cart_remove(request, item_id):
    cart = cart_for_request(request)
    get_object_or_404(cart.cart_items, pk=item_id).delete()
    messages.info(request, "Item removed from your cart.")
    return redirect("store:cart")
