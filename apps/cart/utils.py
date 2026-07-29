from apps.cart.models import Cart, CartItem
from apps.store.models import Wishlist

def merge_guest_cart_and_wishlist(user, old_session_key, new_session_key=None):
    """
    Transfers/merges guest cart items and guest wishlist items to the authenticated user account upon login/registration.
    """
    if not user or not user.is_authenticated:
        return

    # 1. Merge Guest Cart -> User Cart
    try:
        user_cart = Cart.objects.filter(user=user, is_active=True).first()
        if not user_cart:
            user_cart = Cart.objects.create(
                user=user,
                is_active=True,
                session_key=new_session_key or old_session_key
            )

        keys_to_check = [k for k in [old_session_key, new_session_key] if k]
        if keys_to_check:
            guest_carts = Cart.objects.filter(session_key__in=keys_to_check, is_active=True).exclude(pk=user_cart.pk)
            for guest_cart in guest_carts:
                for item in guest_cart.items.filter(is_active=True):
                    user_item, created = CartItem.objects.get_or_create(
                        cart=user_cart,
                        product=item.product,
                        defaults={'quantity': item.quantity, 'unit_price': item.unit_price}
                    )
                    if not created:
                        user_item.quantity += item.quantity
                        user_item.save()
                guest_cart.delete()

        user_cart.user = user
        if new_session_key:
            user_cart.session_key = new_session_key
        user_cart.save()
    except Exception as e:
        print(f"Error merging guest cart: {e}")

    # 2. Merge Guest Wishlist -> User Wishlist
    try:
        keys_to_check = [k for k in [old_session_key, new_session_key] if k]
        if keys_to_check:
            guest_wishlist_items = Wishlist.objects.filter(session_key__in=keys_to_check, user__isnull=True)
            for g_item in guest_wishlist_items:
                if not Wishlist.objects.filter(user=user, product=g_item.product).exists():
                    g_item.user = user
                    g_item.save()
                else:
                    g_item.delete()
    except Exception as e:
        print(f"Error merging guest wishlist: {e}")
