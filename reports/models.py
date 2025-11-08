from django.db import models
from django.utils import timezone
from sales.models import Order, Sale
from products.models import Product
from inventory.models import Inventory
from django.db.models import Sum, Count, Avg

class DailySalesSummary(models.Model):
    date = models.DateField(unique=True)
    total_orders = models.IntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    average_order_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    def __str__(self):
        return f"Sales Summary - {self.date}"
    
    @classmethod
    def update_today_summary(cls):
        today = timezone.now().date()
        orders_today = Order.objects.filter(order_date__date=today)
        
        if orders_today.exists():
            total_orders = orders_today.count()
            total_revenue = sum(order.total_amount for order in orders_today)
            average_order_value = total_revenue / total_orders
            
            summary, created = cls.objects.get_or_create(
                date=today,
                defaults={
                    'total_orders': total_orders,
                    'total_revenue': total_revenue,
                    'average_order_value': average_order_value
                }
            )
            
            if not created:
                summary.total_orders = total_orders
                summary.total_revenue = total_revenue
                summary.average_order_value = average_order_value
                summary.save()
        
        return summary

class ProductPerformance(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    period = models.CharField(max_length=20)  # daily, weekly, monthly
    date = models.DateField()
    units_sold = models.IntegerField(default=0)
    revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    class Meta:
        unique_together = ['product', 'period', 'date']
    
    def __str__(self):
        return f"{self.product.name} - {self.period} - {self.date}"