from django.shortcuts import render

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
