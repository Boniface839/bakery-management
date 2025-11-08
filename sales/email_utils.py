from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags

def send_order_confirmation_email(order, order_items):
    """Send order confirmation email to customer"""
    subject = f"Order Confirmation - Sweet Delights Bakery #{order.id}"
    
    # Prepare context for template
    context = {
        'customer_name': order.customer_name,
        'order_id': order.id,
        'order_date': order.order_date.strftime("%B %d, %Y at %I:%M %p"),
        'total_amount': order.total_amount,
        'payment_method': order.get_payment_method_display(),
        'order_items': [
            {
                'product_name': item.product.name,
                'quantity': item.quantity,
                'total_price': item.total_price()
            }
            for item in order_items
        ]
    }
    
    # Render HTML content
    html_content = render_to_string('emails/order_confirmation.html', context)
    text_content = strip_tags(html_content)  # Fallback text version
    
    # Create email
    email = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email='Sweet Delights Bakery <noreply@example.com>',
        to=[order.customer_email] if order.customer_email else ['customer@example.com']
    )
    email.attach_alternative(html_content, "text/html")
    
    # Send email (will print to console in development)
    email.send()
    print(f"Order confirmation email sent for order #{order.id}")

def send_low_stock_alert(product, current_quantity, threshold):
    """Send low stock alert to admin"""
    subject = f"Low Stock Alert - {product.name}"
    
    message = f"""
    Low Stock Alert!
    
    Product: {product.name}
    Current Quantity: {current_quantity}
    Low Stock Threshold: {threshold}
    
    Please restock this item soon.
    
    Sweet Delights Bakery Inventory System
    """
    
    # In production, you would send to actual admin email
    print(f"LOW STOCK ALERT: {subject}")
    print(message)