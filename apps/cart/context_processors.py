from .models import Cart, CartItem
from .views import _cart_id

def cart_counter(request):
    cart_count = 0
    if request.path.startswith('/admin'):
        return {}
    cart_product_ids = []
    try:
        cart = Cart.objects.filter(session_key=_cart_id(request))
        if cart.exists():
            cart_items = CartItem.objects.filter(cart=cart[0], is_active=True)
            for item in cart_items:
                cart_count += item.quantity
                cart_product_ids.append(item.product.id)
    except Exception:
        pass
    return {
        'cart_count': cart_count,
        'cart_product_ids': cart_product_ids
    }
