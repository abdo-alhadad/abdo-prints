"""What the shop sells: categories and prints."""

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
