from rest_framework import viewsets, generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import transaction
from .models import User, Category, Product, Review, Order
from .serializers import CategorySerializer, ProductSerializer, ReviewSerializer, OrderSerializer
from .permissions import IsOwnerOrReadOnly, IsSeller, IsBuyer

class MarketplaceIndexView(APIView):
    def get(self, request):
        return Response({"message": "Welcome to Marketplace API"})

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class ProductListCreateView(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsSeller()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)

class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsOwnerOrReadOnly]

class ProductReviewView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        return Review.objects.filter(product_id=self.request.parser_context['kwargs']['product_id'])

    def perform_create(self, serializer):
        serializer.save(
            buyer=self.request.user, 
            product_id=self.request.parser_context['kwargs']['product_id']
        )

class OrderCreateView(generics.CreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsBuyer]

    @transaction.atomic
    def perform_create(self, serializer):
        product = serializer.validated_data['product']
        quantity = serializer.validated_data['quantity']

        if product.stock < quantity:
            from rest_framework.exceptions import ValidationError
            raise ValidationError(f"Недостаточно товара на складе. В наличии: {product.stock}")

        product.stock -= quantity
        product.save()

        total_price = product.price * quantity
        serializer.save(buyer=self.request.user, total_price=total_price)