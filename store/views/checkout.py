"""Checkout, the order confirmation and the order lookup page."""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from ..cart_session import cart_for_request
from ..forms import CheckoutForm
from ..models import Order, OrderItem
from ..pricing import cart_totals


def _take_stock(line):
    """Take a line's quantity off the print or the set behind it."""
    item = line.product if line.product_id else line.poster_set
    item.stock = max(item.stock - line.quantity, 0)
    item.save(update_fields=["stock"])


def checkout(request):
    cart = cart_for_request(request)
    if cart.is_empty:
        messages.info(request, "Your cart is empty. Pick a print first.")
        return redirect("store:shop")

    totals = cart_totals(cart)
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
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
            return redirect("store:order_success", number=order.number)
    else:
        form = CheckoutForm()

    return render(request, "store/checkout.html", {"form": form, "cart": cart, **totals})


def order_success(request, number):
    order = get_object_or_404(Order.objects.prefetch_related("items"), number=number)
    first_name = order.full_name.split()[0] if order.full_name else "friend"
    return render(request, "store/order_success.html", {"order": order, "first_name": first_name})


def order_lookup(request):
    """Find an order with its number and the phone it was placed with."""
    order = None
    error = ""
    number = request.GET.get("number", "").strip()
    phone = request.GET.get("phone", "").strip()
    if number and phone:
        order = Order.objects.filter(number__iexact=number).first()
        if order and order.phone != phone:
            order = None
        if not order:
            error = "No order matches that number and phone."
    return render(
        request,
        "store/order_lookup.html",
        {"order": order, "error": error, "number": number, "phone": phone},
    )
