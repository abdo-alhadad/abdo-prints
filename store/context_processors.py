"""Cart numbers and shop settings available in every template."""

from django.conf import settings

from .cart_session import cart_for_request


def storefront(request):
    cart = cart_for_request(request)
    return {
        "cart_count": cart.count,
        "cart_subtotal": cart.subtotal,
        "free_delivery_from": settings.STORE_FREE_DELIVERY_FROM,
        "delivery_fee_amount": settings.STORE_DELIVERY_FEE,
        "store_name": settings.STORE_NAME,
        "nav_categories": None,
    }
