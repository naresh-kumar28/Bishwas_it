from decimal import Decimal
from django.shortcuts import get_object_or_404, redirect, render
from apps.store.models import Product
from .models import Cart, CartItem, ShippingConfig


def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart


def _get_cart_context(request):
    total = Decimal('0.00')
    quantity = 0
    cart_items = []
    coupon_code = ''
    coupon_discount = Decimal('0.00')
    coupon_error = ''
    coupon_obj = None

    try:
        cart = Cart.objects.get(session_key=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        for cart_item in cart_items:
            line_price = cart_item.unit_price if cart_item.unit_price is not None else cart_item.product.selling_price
            total += (line_price * cart_item.quantity)
            quantity += cart_item.quantity
        tax = (Decimal('0.18') * total)

        # --- Coupon logic ---
        session_code = request.session.get('coupon_code', '')
        if session_code:
            from apps.coupons.models import Coupon
            try:
                coupon_obj = Coupon.objects.get(code=session_code)
                is_valid, error_msg = coupon_obj.is_valid(total)
                if is_valid:
                    coupon_code = coupon_obj.code
                    coupon_discount = coupon_obj.calculate_discount(total)
                else:
                    # Coupon became invalid (expired, etc.) — auto-remove
                    coupon_error = error_msg
                    del request.session['coupon_code']
                    request.session.modified = True
            except Coupon.DoesNotExist:
                del request.session['coupon_code']
                request.session.modified = True

        # --- Shipping logic ---
        shipping_config = ShippingConfig.get_config()
        shipping_cost = shipping_config.get_shipping_cost(total)
        free_shipping_threshold = shipping_config.free_shipping_threshold

        grand_total = total + tax - coupon_discount + shipping_cost
    except Cart.DoesNotExist:
        tax = Decimal('0.00')
        shipping_cost = Decimal('0.00')
        free_shipping_threshold = Decimal('0.00')
        grand_total = Decimal('0.00')

    return {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items,
        'tax': tax,
        'coupon_code': coupon_code,
        'coupon_discount': coupon_discount,
        'coupon_error': coupon_error,
        'coupon_obj': coupon_obj,
        'shipping_cost': shipping_cost,
        'free_shipping_threshold': free_shipping_threshold,
        'grand_total': grand_total,
    }


def add_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)

    # Get or create cart by session_key
    cart, created = Cart.objects.get_or_create(session_key=_cart_id(request))
    # If user logged in, attach cart to user when missing
    if request.user.is_authenticated and cart.user is None:
        cart.user = request.user
        cart.save()
    # Get or create cart item
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={
            'quantity': 1,
            'unit_price': product.selling_price,
            'is_active': True,
        },
    )
    if not created:
        cart_item.quantity += 1
        cart_item.save()

    if request.headers.get('HX-Request'):
        context = _get_cart_context(request)
        return render(request, 'partials/cart_container.html', context)
    return redirect('cart')


def remove_cart(request, product_id):
    cart = get_object_or_404(Cart, session_key=_cart_id(request))
    product = get_object_or_404(Product, id=product_id)

    cart_item = get_object_or_404(CartItem, product=product, cart=cart)
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()

    if request.headers.get('HX-Request'):
        context = _get_cart_context(request)
        return render(request, 'partials/cart_container.html', context)
    return redirect('cart')


def remove_cart_item(request, product_id):
    cart = get_object_or_404(Cart, session_key=_cart_id(request))
    product = get_object_or_404(Product, id=product_id)

    cart_item = get_object_or_404(CartItem, product=product, cart=cart)
    cart_item.delete()

    if request.headers.get('HX-Request'):
        context = _get_cart_context(request)
        return render(request, 'partials/cart_container.html', context)
    return redirect('cart')


def cart(request):
    context = _get_cart_context(request)
    return render(request, 'cart.html', context)


def add_cart_ajax(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart, created = Cart.objects.get_or_create(session_key=_cart_id(request))
    if request.user.is_authenticated and cart.user is None:
        cart.user = request.user
        cart.save()

    try:
        qty = int(request.GET.get('quantity', 1))
    except ValueError:
        qty = 1

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={
            'quantity': qty,
            'unit_price': product.selling_price,
            'is_active': True,
        },
    )
    if not created:
        cart_item.quantity += qty
        cart_item.save()

    cart_count = 0
    cart_items = CartItem.objects.filter(cart=cart, is_active=True)
    for item in cart_items:
        cart_count += item.quantity

    view_type = request.GET.get('view', 'detail')
    context = {
        'product': product,
        'cart_count': cart_count,
        'quantity': qty,
    }

    if view_type == 'card':
        return render(request, 'partials/ajax_add_card_response.html', context)
    else:
        return render(request, 'partials/ajax_add_detail_response.html', context)



def checkout(request):
    return render(request, 'checkout.html')


def order_success(request):
    return render(request, 'order_success.html')