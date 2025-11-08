from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='reports_dashboard'),
    path('sales/', views.sales_report, name='sales_report'),
    path('inventory/', views.inventory_report, name='inventory_report'),
    path('customers/', views.customer_insights, name='customer_insights'),
]