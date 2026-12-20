"""What a bag costs: subtotal, delivery and total."""

from decimal import Decimal

from django.conf import settings


def delivery_fee(subtotal):
    if subtotal <= 0:
        return Decimal("0.00")
    if subtotal >= Decimal(settings.STORE_FREE_DELIVERY_FROM):
        return Decimal("0.00")
    return Decimal(settings.STORE_DELIVERY_FEE)


def cart_totals(cart):
    subtotal = cart.subtotal
    fee = delivery_fee(subtotal)
    return {
        "subtotal": subtotal,
        "delivery": fee,
        "total": subtotal + fee,
        "to_free": max(Decimal(settings.STORE_FREE_DELIVERY_FROM) - subtotal, Decimal("0.00")),
    }
