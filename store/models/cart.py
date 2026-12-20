"""The bag: a cart per session and its lines."""

from decimal import Decimal

from django.db import models
from django.db.models import Q


class Cart(models.Model):
    session_key = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart {self.session_key[:8]}…"

    @classmethod
    def for_session(cls, session_key):
        cart, _ = cls.objects.get_or_create(session_key=session_key)
        return cart

    @property
    def items(self):
        return self.cart_items.select_related("product", "product__category", "poster_set", "poster_set__category")

    @property
    def count(self):
        return sum(item.quantity for item in self.items)

    @property
    def subtotal(self):
        return sum((item.line_total for item in self.items), Decimal("0.00"))

    @property
    def is_empty(self):
        return not self.items.exists()

class CartItem(models.Model):
    """One line in the bag: either a single print or a whole poster set."""

    cart = models.ForeignKey(Cart, related_name="cart_items", on_delete=models.CASCADE)
    product = models.ForeignKey("Product", null=True, blank=True, on_delete=models.CASCADE)
    poster_set = models.ForeignKey(
        "PosterSet", null=True, blank=True, on_delete=models.CASCADE, related_name="cart_items"
    )
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["added_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["cart", "product"], condition=Q(product__isnull=False), name="unique_product_per_cart"
            ),
            models.UniqueConstraint(
                fields=["cart", "poster_set"], condition=Q(poster_set__isnull=False), name="unique_set_per_cart"
            ),
        ]

    def __str__(self):
        return f"{self.quantity} × {self.title}"

    @property
    def title(self):
        return self.product.name if self.product_id else self.poster_set.name

    @property
    def unit_price(self):
        return self.product.price if self.product_id else self.poster_set.price

    @property
    def line_total(self):
        return self.unit_price * self.quantity

    @property
    def size_label(self):
        return self.product.size if self.product_id else "Three frames · 50 × 70 cm"

    @property
    def thumb(self):
        return self.product.image if self.product_id else self.poster_set.image

    def get_absolute_url(self):
        return self.product.get_absolute_url() if self.product_id else self.poster_set.get_absolute_url()
