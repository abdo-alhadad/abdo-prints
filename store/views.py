from decimal import Decimal

from django.conf import settings
from django.contrib import messages
from django.db.models import Count, Prefetch, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .context_processors import delivery_fee, get_cart
from .forms import CheckoutForm
from .models import Category, Order, OrderItem, PosterSet, PosterSetItem, Product

SORT_OPTIONS = {
    "new": ("Newest", "-created_at"),
    "price-low": ("Price: low to high", "price"),
    "price-high": ("Price: high to low", "-price"),
    "name": ("A to Z", "name"),
}


def _single_prints(limit=4):
    """Single prints for the top row: featured first, then the newest ones."""
    singles = list(
        Product.objects.filter(is_active=True, is_set=False, is_featured=True).order_by("-created_at")[:limit]
    )
    if len(singles) < limit:
        singles += list(
            Product.objects.filter(is_active=True, is_set=False)
            .exclude(pk__in=[p.pk for p in singles])
            .order_by("-created_at")[: limit - len(singles)]
        )
    return singles


def _sets_with_prints(queryset, limit=None):
    """Sets plus their three prints, in hanging order, in one query each."""
    queryset = queryset.prefetch_related(
        Prefetch(
            "set_items",
            queryset=PosterSetItem.objects.select_related("product", "product__category").order_by("position"),
        )
    )
    return queryset[:limit] if limit else queryset


def home(request):
    categories = Category.objects.filter(is_featured=True).annotate(
        live_products=Count("products", filter=Q(products__is_active=True))
    )
    return render(
        request,
        "store/home.html",
        {
            "categories": categories,
            "singles": _single_prints(4),
            "wall": _single_prints(6),
            "sets": _sets_with_prints(PosterSet.objects.filter(is_featured=True), 6),
        },
    )


def shop(request):
    products = Product.objects.filter(is_active=True).select_related("category")
    categories = Category.objects.all()
    sets = PosterSet.objects.all()

    active_slug = request.GET.get("category", "").strip()
    active_category = None
    if active_slug:
        active_category = Category.objects.filter(slug=active_slug).first()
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
        sets = sets.filter(
            Q(name__icontains=query) | Q(line__icontains=query) | Q(description__icontains=query)
        )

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
            "sets": _sets_with_prints(sets),
            "categories": categories,
            "active_category": active_category,
            "active_slug": active_slug,
            "query": query,
            "sort": sort,
            "sort_options": SORT_OPTIONS,
            "total": len(product_list),
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category"), slug=slug, is_active=True
    )
    related = (
        Product.objects.filter(is_active=True, category=product.category)
        .exclude(pk=product.pk)[:4]
    )
    return render(
        request, "store/product.html", {"product": product, "related": related}
    )


def set_detail(request, slug):
    poster_set = get_object_or_404(_sets_with_prints(PosterSet.objects.all()), slug=slug)
    return render(
        request,
        "store/set.html",
        {
            "poster_set": poster_set,
            "prints": poster_set.items,
            "others": _sets_with_prints(PosterSet.objects.exclude(pk=poster_set.pk), 4),
        },
    )


@require_POST
def set_add(request, slug):
    poster_set = get_object_or_404(PosterSet, slug=slug)
    cart = get_cart(request)
    added = 0
    for item in poster_set.items:
        product = item.product
        if not product.in_stock:
            continue
        line, _ = cart.cart_items.get_or_create(product=product, defaults={"quantity": 0})
        line.quantity = min(line.quantity + 1, max(product.stock, 1), 10)
        line.save()
        added += 1
    if added:
        messages.success(request, f"{poster_set.name} added to your cart.")
    else:
        messages.error(request, f"{poster_set.name} is sold out right now.")
    return redirect("store:cart")


def cart_detail(request):
    cart = get_cart(request)
    subtotal = cart.subtotal
    fee = delivery_fee(subtotal)
    return render(
        request,
        "store/cart.html",
        {
            "cart": cart,
            "subtotal": subtotal,
            "delivery": fee,
            "total": subtotal + fee,
            "to_free": max(Decimal(settings.STORE_FREE_DELIVERY_FROM) - subtotal, Decimal("0.00")),
        },
    )


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if not product.in_stock:
        messages.error(request, f"{product.name} is sold out right now.")
        return redirect(product.get_absolute_url())

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, min(quantity, 10))

    cart = get_cart(request)
    item, created = cart.cart_items.get_or_create(product=product, defaults={"quantity": 0})
    item.quantity = min(item.quantity + quantity, max(product.stock, 1), 10)
    item.save()

    messages.success(request, f"{product.name} added to your cart.")
    if request.POST.get("buy_now"):
        return redirect("store:checkout")
    return redirect(request.POST.get("next") or "store:cart")


@require_POST
def cart_update(request, item_id):
    cart = get_cart(request)
    item = get_object_or_404(cart.cart_items, pk=item_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1
    if quantity <= 0:
        item.delete()
        messages.info(request, "Item removed from your cart.")
    else:
        item.quantity = min(quantity, 10)
        item.save()
    return redirect("store:cart")


@require_POST
def cart_remove(request, item_id):
    cart = get_cart(request)
    item = get_object_or_404(cart.cart_items, pk=item_id)
    item.delete()
    messages.info(request, "Item removed from your cart.")
    return redirect("store:cart")


def checkout(request):
    cart = get_cart(request)
    if cart.is_empty:
        messages.info(request, "Your cart is empty. Pick a print first.")
        return redirect("store:shop")

    subtotal = cart.subtotal
    fee = delivery_fee(subtotal)
    total = subtotal + fee

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.subtotal = subtotal
            order.delivery_fee = fee
            order.total = total
            order.save()
            for item in cart.items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    name=item.product.name,
                    size=item.product.size,
                    price=item.product.price,
                    quantity=item.quantity,
                )
                product = item.product
                product.stock = max(product.stock - item.quantity, 0)
                product.save(update_fields=["stock"])
            cart.cart_items.all().delete()
            return redirect("store:order_success", number=order.number)
    else:
        form = CheckoutForm()

    return render(
        request,
        "store/checkout.html",
        {"form": form, "cart": cart, "subtotal": subtotal, "delivery": fee, "total": total},
    )


def order_success(request, number):
    order = get_object_or_404(Order.objects.prefetch_related("items"), number=number)
    first_name = order.full_name.split()[0] if order.full_name else "friend"
    return render(
        request, "store/order_success.html", {"order": order, "first_name": first_name}
    )


def about(request):
    return render(request, "store/about.html")


def order_lookup(request):
    """Let a customer find an order with its number + phone."""
    order = None
    error = ""
    number = request.GET.get("number", "").strip()
    phone = request.GET.get("phone", "").strip()
    if number and phone:
        order = Order.objects.filter(number__iexact=number).first()
        if order and order.phone != phone:
            order = None
        if not order:
            error = "No order matches that number and phone."
    return render(
        request,
        "store/order_lookup.html",
        {"order": order, "error": error, "number": number, "phone": phone},
    )
