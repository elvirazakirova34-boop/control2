from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'categories', views.CategoryViewSet, basename='category')

urlpatterns = [
    # Главная страница API (проверь, что здесь MarketplaceIndexView)
    path('', views.MarketplaceIndexView.as_view(), name='api-home'),
    
    path('products/', views.ProductListCreateView.as_view(), name='product-list'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('products/<int:product_id>/reviews/', views.ProductReviewView.as_view(), name='product-reviews'),
    path('orders/', views.OrderCreateView.as_view(), name='order-create'),
    
    path('', include(router.urls)),
]