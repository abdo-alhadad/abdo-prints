"""The shop itself: home page, the full listing and a single print."""

from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from ..models import Category, PosterSet, Product

SORT_OPTIONS = {
    "new": ("Newest", "-created_at"),
    "price-low": ("Price: low to high", "price"),
    "price-high": ("Price: high to low", "-price"),
    "name": ("A to Z", "name"),
}


def featured_prints(limit=4):
    """Prints for a short row: featured first, topped up with the newest."""
    chosen = list(
        Product.objects.filter(is_active=True, is_set=False, is_featured=True).order_by("-created_at")[:limit]
    )
    if len(chosen) < limit:
        chosen += list(
            Product.objects.filter(is_active=True, is_set=False)
            .exclude(pk__in=[product.pk for product in chosen])
            .order_by("-created_at")[: limit - len(chosen)]
        )
    return chosen


def home(request):
    categories = Category.objects.filter(is_featured=True).annotate(
        live_products=Count("products", filter=Q(products__is_active=True))
    )
    return render(
        request,
        "store/home.html",
        {
            "categories": categories,
            "singles": featured_prints(4),
            "wall": featured_prints(6),
            "sets": PosterSet.objects.filter(is_featured=True)[:6],
        },
    )


def shop(request):
    products = Product.objects.filter(is_active=True).select_related("category")
    sets = PosterSet.objects.all()

    active_slug = request.GET.get("category", "").strip()
    active_category = Category.objects.filter(slug=active_slug).first() if active_slug else None
    if active_category:
        products = products.filter(category=active_category)
        sets = sets.filter(category=active_category)

    if request.GET.get("kit"):
        products = products.filter(is_set=True)

    query = request.GET.get("q", "").strip()
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(short_line__icontains=query) | Q(description__icontains=query)
        )
        sets = sets.filter(Q(name__icontains=query) | Q(line__icontains=query) | Q(description__icontains=query))

    sort = request.GET.get("sort", "new")
    if sort not in SORT_OPTIONS:
        sort = "new"
    product_list = list(products.order_by(SORT_OPTIONS[sort][1]))

    return render(
        request,
        "store/shop.html",
        {
            "products": product_list,
            "singles": [product for product in product_list if not product.is_set][:4],
            "sets": sets,
            "active_category": active_category,
            "active_slug": active_slug,
            "query": query,
            "sort": sort,
            "sort_options": SORT_OPTIONS,
            "total": len(product_list),
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.select_related("category"), slug=slug, is_active=True)
    related = Product.objects.filter(is_active=True, category=product.category).exclude(pk=product.pk)[:4]
    return render(request, "store/product.html", {"product": product, "related": related})
