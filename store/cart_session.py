"""One small helper: the cart that belongs to the visitor's session."""

from .models import Cart


def cart_for_request(request):
    if not request.session.session_key:
        request.session.create()
    return Cart.for_session(request.session.session_key)
