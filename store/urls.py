from django.urls import path

from .views import cart, catalog, checkout, pages, sets

app_name = "store"

urlpatterns = [
    path("", catalog.home, name="home"),
    path("shop/", catalog.shop, name="shop"),
    path("about/", pages.about, name="about"),
    path("product/<slug:slug>/", catalog.product_detail, name="product"),
    path("sets/<slug:slug>/", sets.set_detail, name="set_detail"),
    path("sets/<slug:slug>/add/", sets.set_add, name="set_add"),
    path("cart/", cart.cart_detail, name="cart"),
    path("cart/add/<int:product_id>/", cart.cart_add, name="cart_add"),
    path("cart/update/<int:item_id>/", cart.cart_update, name="cart_update"),
    path("cart/remove/<int:item_id>/", cart.cart_remove, name="cart_remove"),
    path("checkout/", checkout.checkout, name="checkout"),
    path("order/<str:number>/", checkout.order_success, name="order_success"),
    path("track/", checkout.order_lookup, name="order_lookup"),
    path("track/verify/", checkout.order_lookup_verify, name="order_lookup_verify"),
]
