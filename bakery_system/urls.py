from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from products.views import product_list, product_detail, add_review
from customers.views import register

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', product_list, name='home'),
    path('products/', product_list, name='product_list'),
    path('products/category/<int:category_id>/', product_list, name='product_list_by_category'),
    path('products/product/<int:product_id>/', product_detail, name='product_detail'),
    path('products/product/<int:product_id>/review/', add_review, name='add_review'),
    path('sales/', include('sales.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
    path('accounts/register/', register, name='register'),
    path('reports/', include('reports.urls')),  # ← ADD THIS LINE
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)