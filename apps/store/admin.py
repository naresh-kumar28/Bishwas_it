from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'sku',
        'brand',
        'category',
        'selling_price',
        'stock_qty',
        'is_active',
        'is_featured',
        'is_best_seller',
        'created_at',
    )
    list_filter = (
        'category',
        'brand',
        'is_active',
        'is_featured',
        'is_new_arrival',
        'is_best_seller',
    )
    search_fields = ('title', 'sku', 'brand', 'category__name')
    prepopulated_fields = {'slug': ('title',)}
