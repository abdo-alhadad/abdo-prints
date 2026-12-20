"""Placed orders and the lines copied onto them."""

import uuid
from decimal import Decimal

from django.db import models
from django.urls import reverse


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        SHIPPED = "shipped", "Shipped"
        DELIVERED = "delivered", "Delivered"
        CANCELLED = "cancelled", "Cancelled"

    number = models.CharField(max_length=20, unique=True, editable=False)
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    city = models.CharField(max_length=80)
    address = models.TextField()
    notes = models.TextField(blank=True)
    subtotal = models.DecimalField(max_digits=9, decimal_places=2)
    delivery_fee = models.DecimalField(max_digits=8, decimal_places=2)
    total = models.DecimalField(max_digits=9, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.number} — {self.full_name}"

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = "ABDO-" + uuid.uuid4().hex[:6].upper()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("store:order_success", args=[self.number])

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey("Product", null=True, blank=True, on_delete=models.SET_NULL)
    poster_set = models.ForeignKey("PosterSet", null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=140)
    size = models.CharField(max_length=60, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} × {self.name}"

    @property
    def line_total(self):
        return self.price * self.quantity
