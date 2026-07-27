from django.shortcuts import render
from apps.categories.models import Category
from apps.store.models import Product

# --- User-Facing Frontend Views ---

def home(request):
    from django.utils import timezone
    from datetime import timedelta

    categories = Category.objects.filter(is_active=True)[:7]
    featured_products = Product.objects.filter(is_featured=True, is_active=True)[:4]
    new_arrivals = Product.objects.filter(is_new_arrival=True, is_active=True)[:4]
    best_sellers = Product.objects.filter(is_best_seller=True, is_active=True)[:4]

    # --- Recently Viewed Products ---
    cutoff = timezone.now() - timedelta(days=30)
    recently_viewed = Product.objects.none()

    if request.user.is_authenticated:
        # Logged-in: fetch from database
        from apps.store.models import RecentlyViewedProduct
        rv_entries = (
            RecentlyViewedProduct.objects
            .filter(user=request.user, viewed_at__gte=cutoff)
            .select_related('product')
            .order_by('-viewed_at')[:20]
        )
        # Preserve order by extracting products
        recently_viewed = [entry.product for entry in rv_entries if entry.product.is_active]
    else:
        # Guest: fetch from session
        import time
        viewed_list = request.session.get('recently_viewed', [])
        cutoff_ts = int(time.time()) - (30 * 24 * 3600)  # 30 days in seconds

        # Filter by 30-day cutoff and get product IDs (already ordered newest-first)
        product_ids = [v['id'] for v in viewed_list if v.get('ts', 0) >= cutoff_ts][:20]

        if product_ids:
            # Fetch products and reorder to match session order
            products_map = {p.id: p for p in Product.objects.filter(id__in=product_ids, is_active=True)}
            recently_viewed = [products_map[pid] for pid in product_ids if pid in products_map]

    context = {
        'categories': categories,
        'featured_products': featured_products,
        'new_arrivals': new_arrivals,
        'best_sellers': best_sellers,
        'recently_viewed': recently_viewed,
    }
    return render(request, 'home.html', context)

def about(request):
    return render(request, 'about.html')

def services(request):
    return render(request, 'services.html')


# def product_detail(request):
#     return render(request, 'product_detail.html')

def categories(request):
    return render(request, 'categories.html')
def search(request):
    from django.db.models import Q
    q = request.GET.get('q', '').strip()
    products = []
    if q:
        products = Product.objects.filter(
            Q(title__icontains=q) |
            Q(brand__icontains=q) |
            Q(sku__icontains=q),
            is_active=True
        )[:5]
    return render(request, 'partials/search_preview_fragment.html', {'products': products, 'query': q})

def cart(request):
    return render(request, 'cart.html')

def checkout(request):
    return render(request, 'checkout.html')

def order_success(request):
    return render(request, 'order_success.html')

def account_orders(request):
    return render(request, 'orders.html')

def wishlist(request):
    return render(request, 'wishlist.html')

def profile(request):
    return render(request, 'profile.html')

def addresses(request):
    return render(request, 'addresses.html')

def change_password(request):
    return render(request, 'change_password.html')

def login(request):
    return render(request, 'login.html')

def register(request):
    return render(request, 'register.html')

def forgot_password(request):
    return render(request, 'forgot_password.html')

def dashboard(request):
    return render(request, 'dashboard.html')

def contact(request):
    return render(request, 'contact.html')

def privacy_policy(request):
    return render(request, 'privacy_policy.html')

def terms(request):
    return render(request, 'terms.html')

def refund_policy(request):
    return render(request, 'refund_policy.html')

def page_not_found_view(request, exception=None):
    return render(request, '404.html', status=404)

def server_error_view(request):
    return render(request, '500.html', status=500)


# --- Custom Backend / Admin Panel Views ---

def admin_dashboard(request):
    return render(request, 'admin_dashboard.html')

def admin_orders(request):
    return render(request, 'admin_orders.html')

def admin_products(request):
    return render(request, 'admin_products.html')

def admin_categories(request):
    return render(request, 'admin_categories.html')

def admin_inventory(request):
    return render(request, 'admin_inventory.html')

def admin_customers(request):
    return render(request, 'admin_customers.html')

def admin_returns(request):
    return render(request, 'admin_returns.html')

def admin_coupons(request):
    return render(request, 'admin_coupons.html')

def admin_services(request):
    return render(request, 'admin_services.html')

def admin_reports(request):
    return render(request, 'admin_reports.html')
