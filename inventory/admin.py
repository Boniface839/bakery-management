from django.contrib import admin
from django.utils.html import format_html
from .models import Inventory

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ['product', 'quantity', 'low_stock_threshold', 'stock_status', 'last_restocked']
    list_filter = ['last_restocked']  # Removed 'status' from here
    search_fields = ['product__name']
    list_editable = ['quantity', 'low_stock_threshold']
    
    # Color coding for stock status
    def stock_status(self, obj):
        if obj.is_out_of_stock():
            color = "red"
            status = "Out of Stock"
        elif obj.is_low_stock():
            color = "orange" 
            status = "Low Stock"
        else:
            color = "green"
            status = "In Stock"
        return format_html('<span style="color: {}; font-weight: bold;">{}</span>', color, status)
    
    stock_status.short_description = 'Status'