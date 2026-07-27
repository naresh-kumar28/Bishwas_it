from django.urls import path
from . import views

urlpatterns = [
    # User-Facing Frontend Routes
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('shop/', views.shop, name='shop'),
    path('product-detail/', views.product_detail, name='product_detail'),
    path('categories/', views.categories, name='categories'),
    path('search/', views.search, name='search'),
    path('cart/', views.cart, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-success/', views.order_success, name='order_success'),
    
    # Account & Auth Routes
    path('account/dashboard/', views.dashboard, name='dashboard'),
    path('account/orders/', views.account_orders, name='account_orders'),
    path('account/wishlist/', views.wishlist, name='wishlist'),
    path('account/profile/', views.profile, name='profile'),
    path('account/addresses/', views.addresses, name='addresses'),
    path('account/change-password/', views.change_password, name='change_password'),
    path('account/login/', views.login, name='login'),
    path('account/register/', views.register, name='register'),
    path('account/forgot-password/', views.forgot_password, name='forgot_password'),
    
    # Information & Policy Routes
    path('contact/', views.contact, name='contact'),
    path('privacy-policy/', views.privacy_policy, name='privacy_policy'),
    path('terms/', views.terms, name='terms'),
    path('refund-policy/', views.refund_policy, name='refund_policy'),
    path('404/', views.page_not_found_view, name='404'),
    path('500/', views.server_error_view, name='500'),

    # Custom Admin Panel Routes
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/orders/', views.admin_orders, name='admin_orders'),
    path('admin-panel/products/', views.admin_products, name='admin_products'),
    path('admin-panel/categories/', views.admin_categories, name='admin_categories'),
    path('admin-panel/inventory/', views.admin_inventory, name='admin_inventory'),
    path('admin-panel/customers/', views.admin_customers, name='admin_customers'),
    path('admin-panel/returns/', views.admin_returns, name='admin_returns'),
    path('admin-panel/coupons/', views.admin_coupons, name='admin_coupons'),
    path('admin-panel/services/', views.admin_services, name='admin_services'),
    path('admin-panel/reports/', views.admin_reports, name='admin_reports'),
]