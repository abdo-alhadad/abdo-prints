"""Poster sets: the page for one set and putting it in the bag."""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..cart_session import cart_for_request
from ..models import PosterSet


def set_detail(request, slug):
    poster_set = get_object_or_404(PosterSet.objects.select_related("category"), slug=slug)
    return render(
        request,
        "store/set.html",
        {"poster_set": poster_set, "others": PosterSet.objects.exclude(pk=poster_set.pk)[:4]},
    )


@require_POST
def set_add(request, slug):
    poster_set = get_object_or_404(PosterSet, slug=slug)
    if not poster_set.in_stock:
        messages.error(request, f"{poster_set.name} is sold out right now.")
        return redirect(poster_set.get_absolute_url())

    line, _ = cart_for_request(request).cart_items.get_or_create(poster_set=poster_set, defaults={"quantity": 0})
    line.quantity = min(line.quantity + 1, poster_set.stock, 10)
    line.save()

    messages.success(request, f"{poster_set.name} added to your cart.")
    return redirect("store:cart")
