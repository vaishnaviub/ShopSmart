from rest_framework.decorators import api_view
from rest_framework.response import Response
from products.serializers import ProductSerializer
from .ml_engine import (
    get_popular_products,
    get_content_based_recommendations,
    get_collaborative_recommendations,
    get_hybrid_recommendations,
    get_user_category_profile,
)


@api_view(['GET'])
def popular_recommendations(request):
    limit    = int(request.query_params.get('limit', 10))
    products = get_popular_products(limit)
    return Response({
        'type':    'popular',
        'results': ProductSerializer(products, many=True).data
    })


@api_view(['GET'])
def content_based_recommendations(request, product_id):
    limit    = int(request.query_params.get('limit', 8))
    products = get_content_based_recommendations(product_id, limit)
    return Response({
        'type':              'content_based',
        'source_product_id': product_id,
        'results':           ProductSerializer(products, many=True).data
    })


@api_view(['GET'])
def collaborative_recommendations(request, user_id):
    limit    = int(request.query_params.get('limit', 8))
    products = get_collaborative_recommendations(user_id, limit)
    return Response({
        'type':    'collaborative',
        'user_id': user_id,
        'results': ProductSerializer(products, many=True).data
    })


@api_view(['GET'])
def hybrid_recommendations(request, user_id):
    limit    = int(request.query_params.get('limit', 10))
    products = get_hybrid_recommendations(user_id, limit)

    # Tell the frontend which category is being focused on
    dominant_category, category_scores = get_user_category_profile(user_id)

    return Response({
        'type':             'hybrid',
        'user_id':          user_id,
        'dominant_category': dominant_category.name if dominant_category else None,
        'category_scores':  category_scores,
        'results':          ProductSerializer(products, many=True).data
    })