from django.db import models
from products.models import Product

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
    
    class Meta:
        verbose_name_plural = "Inventory"