from django.urls import path
from . import views

urlpatterns = [
    path('popular/', views.popular_recommendations, name='popular'),
    path('similar/<int:product_id>/', views.content_based_recommendations, name='similar'),
    path('collaborative/<int:user_id>/', views.collaborative_recommendations, name='collaborative'),
    path('for/<int:user_id>/', views.hybrid_recommendations, name='hybrid'),
]
