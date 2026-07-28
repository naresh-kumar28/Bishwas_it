from django.contrib import admin

from apps.cart.models import Cart, CartItem, ShippingConfig

# Register your models here.

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'session_key', 'is_active', 'total_items', 'subtotal', 'created_at', 'updated_at')
    search_fields = ('user__email', 'session_key')
    list_filter = ('is_active',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity', 'unit_price', 'total_price', 'added_at', 'updated_at')
    search_fields = ('product__title', 'cart__user__email')
    readonly_fields = ('added_at', 'updated_at')


@admin.register(ShippingConfig)
class ShippingConfigAdmin(admin.ModelAdmin):
    list_display = ('flat_rate', 'free_shipping_threshold', 'is_active')

    def has_add_permission(self, request):
        # Only allow one instance (singleton)
        return not ShippingConfig.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

