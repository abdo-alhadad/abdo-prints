from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Cart, Category, Order, Product


class StoreTestCase(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Cars", tagline="Classic metal")
        self.product = Product.objects.create(
            category=self.category,
            name="Midnight Red",
            name_ar="أحمر منتصف الليل",
            short_line="Classic coupe",
            description="A red classic coupe.",
            details="250 gsm matte paper\nBlack wood frame",
            price=Decimal("620.00"),
            stock=5,
            image="products/midnight-red.jpg",
        )

    def test_home_page_lists_products(self):
        response = self.client.get(reverse("store:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Midnight Red")

    def test_shop_filters_by_category(self):
        other = Category.objects.create(name="Anime")
        Product.objects.create(
            category=other,
            name="Neon Alley",
            description="Night street.",
            price=Decimal("520.00"),
            image="products/neon-alley.jpg",
        )
        response = self.client.get(reverse("store:shop"), {"category": "cars"})
        self.assertContains(response, "Midnight Red")
        self.assertNotContains(response, "Neon Alley")

    def test_add_to_cart_creates_item(self):
        response = self.client.post(
            reverse("store:cart_add", args=[self.product.id]), {"quantity": 2}
        )
        self.assertEqual(response.status_code, 302)
        cart = Cart.objects.get()
        self.assertEqual(cart.count, 2)
        self.assertEqual(cart.subtotal, Decimal("1240.00"))

    def test_cart_update_and_remove(self):
        self.client.post(reverse("store:cart_add", args=[self.product.id]), {"quantity": 1})
        item = Cart.objects.get().cart_items.get()
        self.client.post(reverse("store:cart_update", args=[item.id]), {"quantity": 3})
        self.assertEqual(Cart.objects.get().count, 3)
        self.client.post(reverse("store:cart_remove", args=[item.id]))
        self.assertTrue(Cart.objects.get().is_empty)

    def test_delivery_is_free_over_threshold(self):
        cheap = Product.objects.create(
            category=self.category,
            name="Small print",
            description="Cheap one.",
            price=Decimal("100.00"),
            image="products/small.jpg",
        )
        self.client.post(reverse("store:cart_add", args=[cheap.id]), {"quantity": 1})
        response = self.client.get(reverse("store:cart"))
        self.assertEqual(response.context["delivery"], Decimal("60.00"))
        self.assertEqual(response.context["total"], Decimal("160.00"))

    def test_checkout_creates_order_and_clears_cart(self):
        self.client.post(reverse("store:cart_add", args=[self.product.id]), {"quantity": 2})
        response = self.client.post(
            reverse("store:checkout"),
            {
                "full_name": "Abdelrahman Al-Hadad",
                "phone": "01012345678",
                "email": "abdo@example.com",
                "city": "Cairo",
                "address": "12 El Nasr Street, Nasr City",
                "notes": "",
            },
        )
        order = Order.objects.get()
        self.assertRedirects(response, reverse("store:order_success", args=[order.number]))
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.total, Decimal("1240.00"))
        self.assertTrue(Cart.objects.get().is_empty)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

    def test_checkout_rejects_bad_phone(self):
        self.client.post(reverse("store:cart_add", args=[self.product.id]), {"quantity": 1})
        response = self.client.post(
            reverse("store:checkout"),
            {
                "full_name": "Abdelrahman Al-Hadad",
                "phone": "123",
                "city": "Cairo",
                "address": "Somewhere",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
        self.assertIn("phone", response.context["form"].errors)

    def test_order_lookup_requires_matching_phone(self):
        order = Order.objects.create(
            full_name="Abdelrahman Al-Hadad",
            phone="01012345678",
            city="Cairo",
            address="Somewhere",
            subtotal=Decimal("620.00"),
            delivery_fee=Decimal("0.00"),
            total=Decimal("620.00"),
        )
        ok = self.client.get(reverse("store:order_lookup"), {"number": order.number, "phone": "01012345678"})
        self.assertContains(ok, order.number)
        bad = self.client.get(reverse("store:order_lookup"), {"number": order.number, "phone": "01000000000"})
        self.assertIsNone(bad.context["order"])
        self.assertContains(bad, "No order matches that number and phone.")
