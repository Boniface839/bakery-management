from django.db import models
from products.models import Product
from sales.email_utils import send_low_stock_alert

class Inventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=0)
    low_stock_threshold = models.IntegerField(default=10)
    last_restocked = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.product.name} - {self.quantity} in stock"
    
    def is_low_stock(self):
        return self.quantity <= self.low_stock_threshold
    
    def is_out_of_stock(self):
        return self.quantity == 0
    
    def save(self, *args, **kwargs):
        # Check if quantity is being updated and is low stock
        if self.pk:  # Only for existing instances
            try:
                old_quantity = Inventory.objects.get(pk=self.pk).quantity
                if self.quantity <= self.low_stock_threshold and old_quantity > self.low_stock_threshold:
                    send_low_stock_alert(self.product, self.quantity, self.low_stock_threshold)
            except Inventory.DoesNotExist:
                pass  # New instance, no old quantity to compare
        
        super().save(*args, **kwargs)
    
    class Meta:
        verbose_name_plural = "Inventory"