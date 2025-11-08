from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product, Category, Review
from inventory.models import Inventory
from .forms import ReviewForm
from inventory.models import Inventory

def product_list(request, category_id=None):
    categories = Category.objects.all()
    query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', 'name')
    
    # Start with all available products
    products = Product.objects.filter(is_available=True)
    
    # Apply search filter if query exists
    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )
    
    # Apply category filter if category_id exists
    if category_id:
        products = products.filter(category_id=category_id)
        current_category = get_object_or_404(Category, id=category_id)
    else:
        current_category = None
    
    # Apply sorting
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'name':
        products = products.order_by('name')
    elif sort_by == 'newest':
        products = products.order_by('-created_at')
    
    # Add inventory status to each product
    for product in products:
        try:
            inventory = Inventory.objects.get(product=product)
            product.in_stock = inventory.quantity > 0
            product.stock_quantity = inventory.quantity
        except Inventory.DoesNotExist:
            product.in_stock = False
            product.stock_quantity = 0
                # Calculate average ratings for each product
    for product in products:
        approved_reviews = Review.objects.filter(product=product, approved=True)
        if approved_reviews:
            product.average_rating = sum(review.rating for review in approved_reviews) / approved_reviews.count()
            product.review_count = approved_reviews.count()
        else:
            product.average_rating = 0
            product.review_count = 0
    
    context = {
        'products': products,
        'categories': categories,
        'current_category': current_category,
        'query': query,
        'sort_by': sort_by,
    }
    return render(request, 'products/product_list.html', context)
@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # Check if user already reviewed this product
    existing_review = Review.objects.filter(product=product, user=request.user).first()
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            if existing_review:
                # Update existing review
                existing_review.rating = form.cleaned_data['rating']
                existing_review.comment = form.cleaned_data['comment']
                existing_review.approved = False  # Needs re-approval
                existing_review.save()
                messages.success(request, 'Your review has been updated!')
            else:
                # Create new review
                review = form.save(commit=False)
                review.product = product
                review.user = request.user
                review.save()
                messages.success(request, 'Thank you for your review! It will be visible after approval.')
            
            return redirect('product_list')
    else:
        if existing_review:
            form = ReviewForm(instance=existing_review)
        else:
            form = ReviewForm()
    
    context = {
        'form': form,
        'product': product,
        'existing_review': existing_review,
    }
    return render(request, 'products/add_review.html', context)

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = product.reviews.filter(approved=True)
    
    # Calculate average rating
    if reviews:
        average_rating = sum(review.rating for review in reviews) / reviews.count()
    else:
        average_rating = 0
    
    context = {
        'product': product,
        'reviews': reviews,
        'average_rating': average_rating,
        'review_count': reviews.count(),
    }
    return render(request, 'products/product_detail.html', context)