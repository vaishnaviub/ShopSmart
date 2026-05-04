from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProductViewSet, CategoryViewSet

product_router = DefaultRouter()
product_router.register(r'', ProductViewSet, basename='product')

category_router = DefaultRouter()
category_router.register(r'', CategoryViewSet, basename='category')

urlpatterns = [
    path('categories/', include(category_router.urls)),  # must come BEFORE product router
    path('', include(product_router.urls)),
]