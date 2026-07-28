from django.shortcuts import render

# --- Account & Auth Views ---

def dashboard(request):
    return render(request, 'dashboard.html')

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
