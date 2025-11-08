from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Count, Avg, Q, Min, Max  # ← ADDED Min, Max here
from sales.models import Order, OrderItem
from products.models import Product, Review
from inventory.models import Inventory
from customers.models import Customer
import json
from django.http import JsonResponse

def is_staff(user):
    return user.is_staff

@login_required
@user_passes_test(is_staff)
def dashboard(request):
    # Date ranges
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Sales data
    total_orders = Order.objects.count()
    total_revenue = Order.objects.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    
    today_orders = Order.objects.filter(order_date__date=today).count()
    today_revenue = Order.objects.filter(
        order_date__date=today
    ).aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    
    week_orders = Order.objects.filter(order_date__date__gte=week_ago).count()
    week_revenue = Order.objects.filter(
        order_date__date__gte=week_ago
    ).aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    
    # Inventory alerts
    low_stock_items = Inventory.objects.filter(quantity__lte=10)
    out_of_stock_items = Inventory.objects.filter(quantity=0)
    
    # Customer data
    total_customers = Customer.objects.count()
    repeat_customers = Order.objects.values('customer_name').annotate(
        order_count=Count('id')
    ).filter(order_count__gt=1).count()
    
    # Product performance
    top_products = OrderItem.objects.values(
        'product__name'
    ).annotate(
        total_sold=Sum('quantity'),
        total_revenue=Sum('unit_price')
    ).order_by('-total_sold')[:5]
    
    # Recent orders
    recent_orders = Order.objects.all().order_by('-order_date')[:5]
    
    context = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'today_orders': today_orders,
        'today_revenue': today_revenue,
        'week_orders': week_orders,
        'week_revenue': week_revenue,
        'low_stock_items': low_stock_items,
        'out_of_stock_items': out_of_stock_items,
        'total_customers': total_customers,
        'repeat_customers': repeat_customers,
        'top_products': top_products,
        'recent_orders': recent_orders,
        'today': today,
    }
    
    return render(request, 'reports/dashboard.html', context)

@login_required
@user_passes_test(is_staff)
def sales_report(request):
    # Get date range from request or default to last 30 days
    days = int(request.GET.get('days', 30))
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=days)
    
    # Sales data
    orders = Order.objects.filter(order_date__date__range=[start_date, end_date])
    daily_sales = []
    
    current_date = start_date
    while current_date <= end_date:
        day_orders = orders.filter(order_date__date=current_date)
        day_revenue = day_orders.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        day_orders_count = day_orders.count()
        
        daily_sales.append({
            'date': current_date.strftime('%Y-%m-%d'),
            'revenue': float(day_revenue),
            'orders': day_orders_count
        })
        
        current_date += timedelta(days=1)
    
    # Payment methods
    payment_methods = orders.values('payment_method').annotate(
        count=Count('id'),
        revenue=Sum('total_amount')
    )
    
    context = {
        'daily_sales': json.dumps(daily_sales),
        'payment_methods': payment_methods,
        'start_date': start_date,
        'end_date': end_date,
        'days': days,
        'total_orders': orders.count(),
        'total_revenue': orders.aggregate(Sum('total_amount'))['total_amount__sum'] or 0,
    }
    
    return render(request, 'reports/sales_report.html', context)

@login_required
@user_passes_test(is_staff)
def inventory_report(request):
    # Inventory status
    inventory_items = Inventory.objects.select_related('product').all()
    
    # Stock status counts
    in_stock = inventory_items.filter(quantity__gt=10).count()
    low_stock = inventory_items.filter(quantity__lte=10, quantity__gt=0).count()
    out_of_stock = inventory_items.filter(quantity=0).count()
    
    # Value calculation
    total_inventory_value = sum(
        item.quantity * item.product.price for item in inventory_items
    )
    
    context = {
        'inventory_items': inventory_items,
        'in_stock': in_stock,
        'low_stock': low_stock,
        'out_of_stock': out_of_stock,
        'total_inventory_value': total_inventory_value,
    }
    
    return render(request, 'reports/inventory_report.html', context)

@login_required
@user_passes_test(is_staff)
def customer_insights(request):
    # Customer data
    customers = Customer.objects.all()
    orders = Order.objects.all()
    
    # Customer order statistics
    customer_orders = orders.values('customer_name', 'customer_phone').annotate(
        order_count=Count('id'),
        total_spent=Sum('total_amount'),
        first_order=Min('order_date'),
        last_order=Max('order_date')
    ).order_by('-total_spent')
    
    # Average customer value
    avg_order_value = orders.aggregate(Avg('total_amount'))['total_amount__avg'] or 0
    
    context = {
        'total_customers': customers.count(),
        'customer_orders': customer_orders,
        'avg_order_value': avg_order_value,
        'total_orders': orders.count(),
    }
    
    return render(request, 'reports/customer_insights.html', context)