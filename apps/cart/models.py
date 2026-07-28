from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.store.models import Product


# Cart model ek shopping cart ko represent karta hai.
# Ye registered user ke liye bhi ho sakta hai aur guest user ke liye session_key se bhi track kiya ja sakta hai.
class Cart(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='carts',
        blank=True,
        null=True,
    )
    # Guest user ke liye session_key store karne ke liye.
    session_key = models.CharField(max_length=40, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        verbose_name_plural = 'Carts'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['session_key']),
        ]

    def __str__(self):
        return f"Cart #{self.pk} ({self.user.email if self.user else 'Guest'})"

    @property
    def total_items(self):
        # Cart mein kitne total items hain (quantity sum).
        return sum(item.quantity for item in self.items.all())

    @property
    def subtotal(self):
        # Cart ka total amount before kisi discount ya shipping ke.
        return sum(item.total_price for item in self.items.all())

    @property
    def is_guest(self):
        # Agar user None hai to guest cart mana jayega.
        return self.user is None


# CartItem model ek individual product line item ko represent karta hai.
class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='cart_items',
    )
    quantity = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    # unit_price store karne se price history preserve rehti hai.
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    added_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('cart', 'product')
        ordering = ['added_at']
        verbose_name_plural = 'Cart Items'

    def save(self, *args, **kwargs):
        # Agar unit_price explicitly set nahi hai to product ka selling price use karein.
        if self.unit_price in (None, Decimal('0')):
            self.unit_price = self.product.selling_price
        super().save(*args, **kwargs)

    @property
    def total_price(self):
        # Quantity * unit price kar ke total price nikalein.
        price = self.unit_price if self.unit_price is not None else self.product.selling_price
        return price * self.quantity

    def __str__(self):
        return f"{self.quantity} × {self.product.title} in Cart #{self.cart.pk}"

