from django.utils.html import format_html

from django.contrib import admin

from .models import Cart, CartItem, Category, Order, OrderItem, PosterSet, PosterSetItem, Product


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ("product", "name", "size", "price", "quantity")
    readonly_fields = ()


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "name_ar", "slug", "product_count", "position", "is_featured")
    list_editable = ("position", "is_featured")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("thumb", "name", "category", "price", "stock", "is_set", "is_active", "is_featured")
    list_display_links = ("thumb", "name")
    list_editable = ("price", "stock", "is_active", "is_featured")
    list_filter = ("category", "is_active", "is_featured", "is_set")
    search_fields = ("name", "short_line", "description")
    prepopulated_fields = {"slug": ("name",)}
    fieldsets = (
        ("Basics", {"fields": ("name", "name_ar", "slug", "category", "short_line", "description")}),
        ("Print details", {"fields": ("details", "size", "edition", "is_set")}),
        ("Pricing & stock", {"fields": ("price", "compare_at_price", "stock")}),
        ("Image", {"fields": ("image",)}),
        ("Visibility", {"fields": ("is_active", "is_featured")}),
    )

    @admin.display(description="")
    def thumb(self, obj):
        if not obj.image:
            return "—"
        return format_html(
            '<img src="{}" style="height:64px;width:46px;object-fit:cover;border-radius:3px;" />',
            obj.image.url,
        )


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("__str__", "count", "subtotal", "updated_at")
    inlines = [CartItemInline]
    readonly_fields = ("session_key", "created_at", "updated_at")

    @admin.display(description="Items")
    def count(self, obj):
        return obj.count

    @admin.display(description="Subtotal (EGP)")
    def subtotal(self, obj):
        return obj.subtotal


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "full_name", "phone", "city", "total", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("number", "full_name", "phone", "email")
    readonly_fields = ("number", "subtotal", "delivery_fee", "total", "created_at")
    inlines = [OrderItemInline]
    date_hierarchy = "created_at"
    list_editable = ("status",)
    fieldsets = (
        ("Order", {"fields": ("number", "status", "created_at")}),
        ("Customer", {"fields": ("full_name", "phone", "email", "city", "address", "notes")}),
        ("Totals (EGP)", {"fields": ("subtotal", "delivery_fee", "total")}),
    )


class PosterSetItemInline(admin.TabularInline):
    model = PosterSetItem
    extra = 0
    fields = ("product", "position")
    ordering = ("position",)


@admin.register(PosterSet)
class PosterSetAdmin(admin.ModelAdmin):
    list_display = ("name", "name_ar", "category", "print_count", "price", "position", "is_featured")
    list_editable = ("position", "is_featured")
    list_filter = ("category", "is_featured")
    search_fields = ("name", "line", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [PosterSetItemInline]
    fieldsets = (
        ("Basics", {"fields": ("name", "name_ar", "slug", "category", "line", "description")}),
        ("Visibility", {"fields": ("position", "is_featured")}),
    )
