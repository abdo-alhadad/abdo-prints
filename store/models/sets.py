"""Poster sets: one artwork printed across three frames."""

from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class PosterSet(models.Model):
    """One artwork printed across three frames that hang in a row."""

    name = models.CharField(max_length=120)
    name_ar = models.CharField(max_length=120, blank=True, help_text="Arabic label shown under the English name.")
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    line = models.CharField(max_length=140, blank=True, help_text="Small line under the set name.")
    description = models.TextField(blank=True)
    category = models.ForeignKey("Category", related_name="sets", on_delete=models.PROTECT)
    image = models.ImageField(
        upload_to="sets/",
        help_text="The whole artwork in one file. The page cuts it into three frames, so it must read well split in three.",
    )
    source_product = models.ForeignKey(
        "Product",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="set_images",
        help_text="The print this artwork was cut from.",
    )
    price = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=15)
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
    def in_stock(self):
        return self.stock > 0
