from django.shortcuts import render, get_object_or_404
from .models import Product, Category
from inventory.models import Inventory

def product_list(request, category_id=None):
    categories = Category.objects.all()
    
    if category_id:
        products = Product.objects.filter(category_id=category_id, is_available=True)
        current_category = get_object_or_404(Category, id=category_id)
    else:
        products = Product.objects.filter(is_available=True)
        current_category = None
    
    # Add inventory status to each product
    for product in products:
        try:
            inventory = Inventory.objects.get(product=product)
            product.in_stock = inventory.quantity > 0
            product.stock_quantity = inventory.quantity
        except Inventory.DoesNotExist:
            product.in_stock = False
            product.stock_quantity = 0
    
    context = {
        'products': products,
        'categories': categories,
        'current_category': current_category,
    }
    return render(request, 'products/product_list.html', context)