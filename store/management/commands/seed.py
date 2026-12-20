"""Fill the store with the starting catalogue.

    python manage.py seed           add or update everything
    python manage.py seed --fresh   wipe the shop first
"""

import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from store.models import Category, PosterSet, Product
from store.seed_data import CATEGORIES, CATEGORY_DETAILS, PRODUCTS, SETS

SEED_DIR = Path(settings.BASE_DIR) / "store" / "static" / "store" / "seed"


def _copy_photo(source_name, target_dir, target_name):
    """Copy a bundled photo into MEDIA_ROOT and return its path for the field."""
    source = SEED_DIR / source_name
    if not source.exists():
        return None
    target_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target_dir / target_name)
    return f"{target_dir.name}/{target_name}"


class Command(BaseCommand):
    help = "Fill the store with categories, prints and poster sets."

    def add_arguments(self, parser):
        parser.add_argument("--fresh", action="store_true", help="Delete existing prints and categories first.")

    def handle(self, *args, **options):
        if options["fresh"]:
            Product.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write("Cleared the shop.")

        media = Path(settings.MEDIA_ROOT)
        categories = self._categories(media)
        products = self._products(media, categories)
        self._sets(media, categories)

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. {len(categories)} categories, {len(products)} prints, {len(SETS)} poster sets."
            )
        )

    def _categories(self, media):
        categories = {}
        for position, (slug, name, arabic, tagline, photo) in enumerate(CATEGORIES):
            category, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={"name": name, "tagline": tagline, "position": position, "is_featured": True},
            )
            image = _copy_photo(photo, media / "categories", f"{slug}.jpg")
            if image:
                category.image.name = image
                category.save(update_fields=["image"])
            categories[slug] = category
        return categories

    def _products(self, media, categories):
        products = {}
        for slug, name, arabic, category_slug, price, line, description, is_set, photo, featured, stock in PRODUCTS:
            product, _ = Product.objects.update_or_create(
                slug=slug,
                defaults={
                    "category": categories[category_slug],
                    "name": name,
                    "name_ar": arabic,
                    "short_line": line,
                    "description": description,
                    "details": CATEGORY_DETAILS[category_slug],
                    "price": price,
                    "size": "50 × 70 cm",
                    "edition": "Set of 3" if is_set else "Open edition",
                    "is_set": is_set,
                    "stock": stock,
                    "is_active": True,
                    "is_featured": featured,
                },
            )
            image = _copy_photo(photo, media / "products", f"{slug}.jpg")
            if image:
                product.image.name = image
                product.save(update_fields=["image"])
            products[slug] = product
        return products

    def _sets(self, media, categories):
        for position, (slug, name, arabic, category_slug, line, price, source_slug) in enumerate(SETS):
            source = Product.objects.filter(slug=source_slug).first()
            poster_set, _ = PosterSet.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "name_ar": arabic,
                    "line": line,
                    "category": categories[category_slug],
                    "price": price,
                    "position": position,
                    "is_featured": True,
                    "source_product": source,
                    "description": (
                        f"{source.name} printed once and hung as three frames. The artwork runs straight "
                        "across the three, so the wall reads as one picture instead of three. Three frames "
                        "of 50 × 70 cm, packed together so the spacing stays right."
                    ),
                },
            )
            image = _copy_photo(Path("sets") / f"{slug}.jpg", media / "sets", f"{slug}.jpg")
            if image:
                poster_set.image.name = image
                poster_set.save(update_fields=["image"])

        PosterSet.objects.exclude(slug__in=[row[0] for row in SETS]).delete()
