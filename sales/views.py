from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
import json
from products.models import Product
from inventory.models import Inventory
from .models import Cart, CartItem, Order, OrderItem
from .email_utils import send_order_confirmation_email, send_low_stock_alert

def get_or_create_cart(request):
    if not request.session.session_key:
        request.session.create()
    
    session_key = request.session.session_key
    cart, created = Cart.objects.get_or_create(session_key=session_key)
    return cart

def add_to_cart(request, product_id):
    cart = get_or_create_cart(request)
    product = get_object_or_404(Product, id=product_id)
    
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart, 
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    return redirect('product_list')

def view_cart(request):
    cart = get_or_create_cart(request)
    cart_items = cart.items.all()
    total = cart.total_price()
    
    context = {
        'cart_items': cart_items,
        'total': total,
        'cart': cart
    }
    return render(request, 'sales/cart.html', context)

def update_cart_item(request, item_id):
    if request.method == 'POST':
        data = json.loads(request.body)
        quantity = data.get('quantity', 1)
        
        cart_item = get_object_or_404(CartItem, id=item_id)
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()
        
        cart = get_or_create_cart(request)
        return JsonResponse({
            'success': True,
            'item_total': cart_item.total_price(),
            'cart_total': cart.total_price()
        })

def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.delete()
    return redirect('view_cart')

def checkout(request):
    cart = get_or_create_cart(request)
    cart_items = cart.items.all()
    
    if not cart_items:
        return redirect('view_cart')
    
    if request.method == 'POST':
        # Create order
        order = Order.objects.create(
            customer_name=request.POST.get('customer_name'),
            customer_phone=request.POST.get('customer_phone'),
            customer_email=request.POST.get('customer_email', ''),
            customer_address=request.POST.get('customer_address', ''),
            total_amount=cart.total_price(),
            payment_method=request.POST.get('payment_method', 'cash'),
            notes=request.POST.get('notes', '')
        )
        
        # Create order items and update inventory
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                unit_price=cart_item.product.price
            )
            
            # Update inventory
            try:
                inventory = Inventory.objects.get(product=cart_item.product)
                inventory.quantity -= cart_item.quantity
                inventory.save()
            except Inventory.DoesNotExist:
                pass
        
        # Send order confirmation email
        send_order_confirmation_email(order, cart_items)
        
        # Clear the cart
        cart.items.all().delete()
        
        return redirect('order_confirmation', order_id=order.id)
    
    context = {
        'cart_items': cart_items,
        'total': cart.total_price(),
        'cart': cart
    }
    return render(request, 'sales/checkout.html', context)

def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    context = {
        'order': order,
        'order_items': order.items.all()
    }
    return render(request, 'sales/order_confirmation.html', context)

def order_history(request):
    # Simple order history - in real app, you'd link to customer accounts
    orders = Order.objects.all().order_by('-order_date')[:10]  # Last 10 orders
    context = {
        'orders': orders
    }
    return render(request, 'sales/order_history.html', context)