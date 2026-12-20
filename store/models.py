import uuid
from decimal import Decimal

from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=80)
    name_ar = models.CharField(max_length=80, blank=True, help_text="Arabic label shown under the English name.")
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    tagline = models.CharField(max_length=140, blank=True)
    image = models.ImageField(upload_to="categories/", blank=True)
    position = models.PositiveIntegerField(default=0, help_text="Lower numbers show first.")
    is_featured = models.BooleanField(default=True)

    class Meta:
        ordering = ["position", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"{reverse('store:shop')}?category={self.slug}"

    @property
    def product_count(self):
        return self.products.filter(is_active=True).count()


class Product(models.Model):
    category = models.ForeignKey(Category, related_name="products", on_delete=models.PROTECT)
    name = models.CharField(max_length=120)
    name_ar = models.CharField(max_length=120, blank=True, help_text="Arabic name shown under the English one.")
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    short_line = models.CharField(
        max_length=120, blank=True, help_text="Small line under the name, e.g. 'Racing typographic set'."
    )
    description = models.TextField(help_text="A few sentences shown on the product page.")
    details = models.TextField(blank=True, help_text="Paper, ink, framing details. One point per line.")
    price = models.DecimalField(max_digits=8, decimal_places=2)
    compare_at_price = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True, help_text="Optional old price."
    )
    size = models.CharField(max_length=60, default="50 × 70 cm")
    edition = models.CharField(max_length=60, blank=True, default="Open edition")
    is_set = models.BooleanField(default=False, help_text="A set of several prints.")
    stock = models.PositiveIntegerField(default=25)
    image = models.ImageField(upload_to="products/")
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("store:product", args=[self.slug])

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def on_sale(self):
        return bool(self.compare_at_price and self.compare_at_price > self.price)

    @property
    def detail_lines(self):
        return [line.strip() for line in self.details.splitlines() if line.strip()]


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
        return self.cart_items.select_related("product", "product__category")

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
    cart = models.ForeignKey(Cart, related_name="cart_items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["added_at"]
        constraints = [
            models.UniqueConstraint(fields=["cart", "product"], name="unique_product_per_cart")
        ]

    def __str__(self):
        return f"{self.quantity} × {self.product.name}"

    @property
    def line_total(self):
        return self.product.price * self.quantity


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
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=140)
    size = models.CharField(max_length=60, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} × {self.name}"

    @property
    def line_total(self):
        return self.price * self.quantity


class PosterSet(models.Model):
    """Three prints that hang together as one row on the wall."""

    name = models.CharField(max_length=120)
    name_ar = models.CharField(max_length=120, blank=True, help_text="Arabic label shown under the English name.")
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    line = models.CharField(max_length=140, blank=True, help_text="Small line under the set name.")
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, related_name="sets", on_delete=models.PROTECT)
    prints = models.ManyToManyField(Product, through="PosterSetItem", related_name="sets")
    position = models.PositiveIntegerField(default=0, help_text="Lower numbers show first.")
    is_featured = models.BooleanField(default=True)

    class Meta:
        ordering = ["position", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("store:set_detail", args=[self.slug])

    @property
    def items(self):
        return self.set_items.select_related("product", "product__category").order_by("position")

    @property
    def print_count(self):
        return len(self.items)

    @property
    def price(self):
        return sum((item.product.price for item in self.items), Decimal("0.00"))

    @property
    def all_in_stock(self):
        return all(item.product.in_stock for item in self.items)


class PosterSetItem(models.Model):
    poster_set = models.ForeignKey(PosterSet, related_name="set_items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name="set_items", on_delete=models.CASCADE)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["poster_set", "product"], name="unique_product_per_set")
        ]

    def __str__(self):
        return f"{self.poster_set.name} · {self.product.name}"
