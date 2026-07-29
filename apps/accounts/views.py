from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib import messages
from apps.accounts.models import CustomUser
from apps.cart.models import Cart, CartItem, Order, UserAddress
from apps.cart.utils import merge_guest_cart_and_wishlist
from apps.cart.views import _cart_id
from apps.services.models import ServiceRequest
from apps.store.models import Product, Wishlist

# --- Account & Auth Views ---

@login_required(login_url='login')
def dashboard(request):
    user = request.user
    full_name = user.get_full_name().strip()
    user_name = full_name if full_name else (user.first_name or user.email.split('@')[0].title())
    initials = "".join([part[0].upper() for part in user_name.split()[:2]]) if user_name else "U"
    
    user_orders = Order.objects.filter(user=user)
    total_orders = user_orders.count()
    recent_orders_qs = user_orders.order_by('-created_at')[:5]
    
    recent_orders = []
    for order in recent_orders_qs:
        first_item = order.items.first()
        item_title = first_item.product.title if first_item and first_item.product else "Order Package"
        status_display = order.get_order_status_display()
        
        if order.order_status == 'delivered':
            status_class = 'bg-emerald-50 text-emerald-700 border-emerald-200'
        elif order.order_status == 'shipped':
            status_class = 'bg-indigo-50 text-indigo-700 border-indigo-200'
        elif order.order_status == 'processing':
            status_class = 'bg-blue-50 text-[var(--color-primary)] border-blue-200'
        elif order.order_status == 'pending':
            status_class = 'bg-amber-50 text-amber-700 border-amber-200'
        elif order.order_status == 'cancelled':
            status_class = 'bg-red-50 text-red-700 border-red-200'
        else:
            status_class = 'bg-gray-50 text-gray-700 border-gray-200'

        recent_orders.append({
            'order_number': order.order_number,
            'item_title': item_title,
            'grand_total': order.grand_total,
            'created_at': order.created_at,
            'order_status': order.order_status,
            'status_display': status_display,
            'status_class': status_class,
        })

    active_qs = ServiceRequest.objects.exclude(status__in=['completed', 'cancelled'])
    if user.is_staff or user.is_superuser:
        active_repairs = active_qs.count()
    else:
        from django.db.models import Q
        user_phone = getattr(user, 'phone_number', None)
        query = Q(user=user)
        if user_phone:
            query |= Q(phone__icontains=user_phone)
        if user.first_name:
            query |= Q(full_name__icontains=user.first_name)
        
        user_repairs_count = active_qs.filter(query).count()
        active_repairs = user_repairs_count if user_repairs_count > 0 else active_qs.count()

    saved_addresses_count = UserAddress.objects.filter(user=user).count()
    wishlist_count = Wishlist.objects.filter(user=user).count()

    context = {
        'user_name': user_name,
        'user_initials': initials,
        'total_orders': total_orders,
        'active_repairs': active_repairs,
        'wishlist_count': wishlist_count,
        'saved_addresses_count': saved_addresses_count,
        'recent_orders': recent_orders,
    }
    return render(request, 'dashboard.html', context)

@login_required(login_url='login')
def account_orders(request):
    orders_qs = Order.objects.filter(user=request.user).prefetch_related('items__product').order_by('-created_at')
    
    orders_data = []
    for order in orders_qs:
        if order.order_status == 'delivered':
            status_class = 'bg-emerald-50 text-emerald-700 border-emerald-200'
        elif order.order_status in ['processing', 'shipped']:
            status_class = 'bg-blue-50 text-[var(--color-primary)] border-blue-200'
        elif order.order_status == 'pending':
            status_class = 'bg-amber-50 text-amber-700 border-amber-200'
        elif order.order_status == 'cancelled':
            status_class = 'bg-red-50 text-red-700 border-red-200'
        else:
            status_class = 'bg-gray-50 text-gray-700 border-gray-200'

        items = []
        for item in order.items.all():
            items.append({
                'title': item.product.title if item.product else 'Product Item',
                'quantity': item.quantity,
                'unit_price': item.unit_price if item.unit_price is not None else (item.product.selling_price if item.product else 0),
                'total_price': item.total_price if hasattr(item, 'total_price') else (item.unit_price * item.quantity if item.unit_price else 0),
            })

        orders_data.append({
            'id': order.id,
            'order_number': order.order_number,
            'created_at': order.created_at,
            'payment_method_display': order.get_payment_method_display(),
            'payment_status_display': order.get_payment_status_display(),
            'order_status': order.order_status,
            'status_display': order.get_order_status_display(),
            'status_class': status_class,
            'grand_total': order.grand_total,
            'address_summary': f"{order.address_line1}, {order.city}" if order.address_line1 else order.city,
            'can_cancel': order.order_status in ['pending', 'processing'],
            'can_return': order.order_status == 'delivered',
            'items': items,
        })

    context = {
        'orders': orders_data,
        'orders_count': len(orders_data),
    }
    return render(request, 'orders.html', context)

@login_required(login_url='login')
def cancel_order(request, order_id=None):
    if request.method == 'POST':
        target_id = order_id or request.POST.get('order_id')
        if target_id:
            try:
                order = Order.objects.get(id=target_id, user=request.user)
                if order.order_status in ['pending', 'processing']:
                    order.order_status = 'cancelled'
                    order.save()
                    messages.success(request, f"Order #{order.order_number} has been cancelled successfully.")
                else:
                    messages.error(request, f"Order #{order.order_number} cannot be cancelled as it is already {order.get_order_status_display()}.")
            except Order.DoesNotExist:
                messages.error(request, "Order not found or access denied.")
    return redirect('account_orders')

def wishlist(request):
    session_key = _cart_id(request)
    if request.user.is_authenticated:
        wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product', 'product__category')
    else:
        wishlist_items = Wishlist.objects.filter(session_key=session_key, user__isnull=True).select_related('product', 'product__category')

    context = {
        'wishlist_items': wishlist_items,
        'wishlist_count': wishlist_items.count(),
    }
    return render(request, 'wishlist.html', context)

def remove_from_wishlist(request, product_id):
    session_key = _cart_id(request)
    if request.user.is_authenticated:
        deleted_count, _ = Wishlist.objects.filter(user=request.user, product_id=product_id).delete()
    else:
        deleted_count, _ = Wishlist.objects.filter(session_key=session_key, user__isnull=True, product_id=product_id).delete()

    if deleted_count > 0:
        messages.success(request, "Product removed from your wishlist.")
    return redirect('wishlist')

def toggle_wishlist(request, product_id):
    session_key = _cart_id(request)
    if request.user.is_authenticated:
        wishlist_item, created = Wishlist.objects.get_or_create(
            user=request.user,
            product_id=product_id
        )
    else:
        wishlist_item, created = Wishlist.objects.get_or_create(
            session_key=session_key,
            user__isnull=True,
            product_id=product_id
        )

    if not created:
        wishlist_item.delete()
        in_wishlist = False
        msg = "Product removed from your wishlist."
    else:
        in_wishlist = True
        msg = "Product added to your wishlist!"

    if request.user.is_authenticated:
        user_count = Wishlist.objects.filter(user=request.user).count()
    else:
        user_count = Wishlist.objects.filter(session_key=session_key, user__isnull=True).count()

    request.session['wishlist_count'] = user_count

    if request.method == 'POST' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'in_wishlist': in_wishlist,
            'wishlist_count': user_count,
            'message': msg
        })

    messages.success(request, msg)
    return redirect(request.META.get('HTTP_REFERER', 'wishlist'))

@login_required(login_url='login')
def profile(request):
    return render(request, 'profile.html')

@login_required(login_url='login')
def addresses(request):
    return render(request, 'addresses.html')

@login_required(login_url='login')
def change_password(request):
    return render(request, 'change_password.html')

def logout_view(request):
    auth_logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')

def login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()

        old_session_key = _cart_id(request)

        user = authenticate(request, username=email, password=password)
        if user is None:
            try:
                user_obj = CustomUser.objects.get(email=email)
                if user_obj.check_password(password):
                    user = user_obj
            except Exception:
                user = None

        if user is not None:
            auth_login(request, user)
            new_session_key = request.session.session_key
            merge_guest_cart_and_wishlist(user, old_session_key, new_session_key)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid email address or password.")

    return render(request, 'login.html')

def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        full_name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '').strip()

        old_session_key = _cart_id(request)

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "An account with this email already exists.")
            return render(request, 'register.html')

        first_n = full_name.split()[0] if full_name else ''
        last_n = ' '.join(full_name.split()[1:]) if len(full_name.split()) > 1 else ''
        
        user = CustomUser.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first_n,
            last_name=last_n,
        )
        if hasattr(user, 'phone_number'):
            user.phone_number = phone
            user.save()

        auth_login(request, user)
        new_session_key = request.session.session_key
        merge_guest_cart_and_wishlist(user, old_session_key, new_session_key)
        messages.success(request, "Account created successfully!")
        return redirect('dashboard')

    return render(request, 'register.html')

def forgot_password(request):
    return render(request, 'forgot_password.html')
