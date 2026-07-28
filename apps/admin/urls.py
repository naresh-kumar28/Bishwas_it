from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('orders/', views.admin_orders, name='admin_orders'),
    path('products/', views.admin_products, name='admin_products'),
    path('categories/', views.admin_categories, name='admin_categories'),
    path('inventory/', views.admin_inventory, name='admin_inventory'),
    path('customers/', views.admin_customers, name='admin_customers'),
    path('returns/', views.admin_returns, name='admin_returns'),
    path('coupons/', views.admin_coupons, name='admin_coupons'),
    path('services/', views.admin_services, name='admin_services'),
    path('reports/', views.admin_reports, name='admin_reports'),
]
