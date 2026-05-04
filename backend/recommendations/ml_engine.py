"""
ML Engine — ShopSmart Recommendation Engine
============================================
Hybrid recommendations with category-awareness:
- If user has a dominant category (>50% interactions), recommend within that category
- Otherwise use SVD collaborative + KNN content-based hybrid
"""

import os
import pickle
import numpy as np
from collections import defaultdict, Counter

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, '..', '..', 'models')

SVD_PATH      = os.path.join(MODELS_DIR, 'svd_model.pkl')
KNN_PATH      = os.path.join(MODELS_DIR, 'knn_model.pkl')
FEATURES_PATH = os.path.join(MODELS_DIR, 'product_features.pkl')

_svd_model      = None
_knn_model      = None
_features_model = None


def _load_svd():
    global _svd_model
    if _svd_model is None and os.path.exists(SVD_PATH):
        with open(SVD_PATH, 'rb') as f:
            _svd_model = pickle.load(f)
    return _svd_model


def _load_knn():
    global _knn_model
    if _knn_model is None and os.path.exists(KNN_PATH):
        with open(KNN_PATH, 'rb') as f:
            _knn_model = pickle.load(f)
    return _knn_model


# =============================================================================
# HELPER — detect user's dominant category from interactions
# =============================================================================

def get_user_category_profile(user_id):
    """
    Returns:
      - dominant_category: Category object if user has a clear preference, else None
      - category_counts: dict of {category_name: interaction_count}
    """
    from users.models import UserInteraction

    WEIGHTS = {'view': 1, 'cart': 2, 'purchase': 5, 'rating': 3}

    interactions = UserInteraction.objects.filter(
        user_id=user_id
    ).select_related('product__category').values(
        'product__category__id',
        'product__category__name',
        'interaction_type',
    )

    category_scores = defaultdict(float)
    total_score = 0.0

    for row in interactions:
        cat_name = row['product__category__name']
        if not cat_name:
            continue
        w = WEIGHTS.get(row['interaction_type'], 1)
        category_scores[cat_name] += w
        total_score += w

    if not category_scores or total_score == 0:
        return None, {}

    # Find dominant category — must be >40% of all interactions
    top_cat_name = max(category_scores, key=category_scores.get)
    top_score    = category_scores[top_cat_name]
    dominance    = top_score / total_score

    if dominance >= 0.40:
        from products.models import Category
        try:
            dominant_category = Category.objects.get(name=top_cat_name)
            return dominant_category, dict(category_scores)
        except Category.DoesNotExist:
            pass

    return None, dict(category_scores)


def get_user_recent_categories(user_id, limit=10):
    """Returns list of category IDs from user's most recent interactions."""
    from users.models import UserInteraction

    recent = UserInteraction.objects.filter(
        user_id=user_id
    ).select_related('product__category').order_by(
        '-created_at'
    ).values('product__category__id')[:limit]

    return list({r['product__category__id'] for r in recent if r['product__category__id']})


# =============================================================================
# 1. POPULARITY-BASED
# =============================================================================

def get_popular_products(limit=10, category=None):
    """Top products by rating + interaction count, optionally filtered by category."""
    from products.models import Product
    from django.db.models import Count

    qs = Product.objects.annotate(
        interaction_count=Count('interactions')
    )
    if category:
        qs = qs.filter(category=category)

    return list(qs.order_by('-rating', '-interaction_count')[:limit])


# =============================================================================
# 2. CONTENT-BASED — KNN on TF-IDF
# =============================================================================

def get_content_based_recommendations(product_id, limit=8):
    knn_data = _load_knn()
    if knn_data:
        return _knn_recommend(product_id, limit, knn_data)
    return _db_content_recommend(product_id, limit)


def _knn_recommend(product_id, limit, knn_data):
    from products.models import Product

    knn          = knn_data['knn']
    tfidf_matrix = knn_data['tfidf_matrix']
    pid_to_idx   = knn_data['pid_to_idx']
    idx_to_pid   = knn_data['idx_to_pid']

    if product_id not in pid_to_idx:
        return _db_content_recommend(product_id, limit)

    idx         = pid_to_idx[product_id]
    product_vec = tfidf_matrix[idx]

    n_neighbors = min(limit + 1, tfidf_matrix.shape[0])
    distances, indices = knn.kneighbors(product_vec, n_neighbors=n_neighbors)

    similar_pids = [
        idx_to_pid[i] for i in indices.flatten()
        if idx_to_pid[i] != product_id
    ][:limit]

    if not similar_pids:
        return _db_content_recommend(product_id, limit)

    products = {p.id: p for p in Product.objects.filter(id__in=similar_pids)}
    return [products[pid] for pid in similar_pids if pid in products]


def _db_content_recommend(product_id, limit):
    from products.models import Product
    try:
        source = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return []

    same_cat = list(
        Product.objects.filter(category=source.category)
        .exclude(id=product_id)
        .order_by('-rating')[:limit]
    )
    if len(same_cat) < limit:
        price_fill = list(
            Product.objects.filter(
                price__gte=source.price * 0.7,
                price__lte=source.price * 1.3,
            ).exclude(id=product_id)
            .exclude(id__in=[p.id for p in same_cat])
            .order_by('-rating')[:limit - len(same_cat)]
        )
        same_cat += price_fill
    return same_cat


# =============================================================================
# 3. COLLABORATIVE FILTERING — SVD
# =============================================================================

def get_collaborative_recommendations(user_id, limit=8, category=None):
    svd_data = _load_svd()
    if svd_data and user_id in svd_data['user_idx']:
        return _svd_recommend(user_id, limit, svd_data, category=category)
    return _live_collaborative(user_id, limit, category=category)


def _svd_recommend(user_id, limit, svd_data, category=None):
    from products.models import Product

    user_factors = svd_data['user_factors']
    item_factors = svd_data['item_factors']
    user_idx     = svd_data['user_idx']
    product_idx  = svd_data['product_idx']
    matrix       = svd_data['matrix']

    ui       = user_idx[user_id]
    user_vec = user_factors[ui]
    scores   = user_vec @ item_factors.T

    already_seen  = set(np.where(matrix[ui] > 0)[0])
    ranked        = np.argsort(scores)[::-1]
    idx_to_pid    = {v: k for k, v in product_idx.items()}

    recommended_pids = []
    for idx in ranked:
        if idx not in already_seen:
            pid = idx_to_pid.get(idx)
            if pid is not None:
                recommended_pids.append(pid)
        if len(recommended_pids) >= limit * 3:  # fetch extra for category filtering
            break

    if not recommended_pids:
        return get_popular_products(limit, category=category)

    products_qs = Product.objects.filter(id__in=recommended_pids)
    if category:
        products_qs = products_qs.filter(category=category)

    products = {p.id: p for p in products_qs}
    result = [products[pid] for pid in recommended_pids if pid in products]

    if len(result) < limit:
        result += get_popular_products(limit - len(result), category=category)

    return result[:limit]


def _live_collaborative(user_id, limit, category=None):
    from products.models import Product
    from users.models import UserInteraction

    WEIGHTS = {'view': 1, 'cart': 2, 'purchase': 5, 'rating': 3}

    interactions = UserInteraction.objects.all().values(
        'user_id', 'product_id', 'interaction_type', 'rating'
    )
    matrix = defaultdict(lambda: defaultdict(float))
    for row in interactions:
        w = (row['rating'] if row['interaction_type'] == 'rating' and row['rating']
             else WEIGHTS.get(row['interaction_type'], 1))
        matrix[row['user_id']][row['product_id']] += w

    if user_id not in matrix:
        return get_popular_products(limit, category=category)

    user_vec  = matrix[user_id]
    user_seen = set(user_vec.keys())

    def cosine(a, b):
        common = set(a) & set(b)
        if not common:
            return 0.0
        dot = sum(a[k] * b[k] for k in common)
        na  = np.sqrt(sum(v ** 2 for v in a.values()))
        nb  = np.sqrt(sum(v ** 2 for v in b.values()))
        return dot / (na * nb) if na and nb else 0.0

    sims = sorted(
        [(oid, cosine(user_vec, ovec)) for oid, ovec in matrix.items() if oid != user_id],
        key=lambda x: x[1], reverse=True
    )[:5]

    if not sims:
        return get_popular_products(limit, category=category)

    scores = defaultdict(float)
    for oid, sim in sims:
        for pid, score in matrix[oid].items():
            if pid not in user_seen:
                scores[pid] += sim * score

    top_pids = sorted(scores, key=scores.get, reverse=True)[:limit * 3]
    qs = Product.objects.filter(id__in=top_pids)
    if category:
        qs = qs.filter(category=category)

    products = {p.id: p for p in qs}
    result = [products[pid] for pid in top_pids if pid in products][:limit]

    if len(result) < limit:
        result += get_popular_products(limit - len(result), category=category)

    return result[:limit]


# =============================================================================
# 4. HYBRID — category-aware personalised recommendations
# =============================================================================

def get_hybrid_recommendations(user_id, limit=10):
    """
    Steps:
    1. Detect user's dominant category from interaction history
    2. If dominant category found (>=40% of interactions) → filter all recs to that category
    3. Mix 60% SVD collaborative + 40% content-based within that category
    4. Fall back to popular within that category if not enough results
    """
    from users.models import UserInteraction
    from django.db.models import Count

    # ── Step 1: detect dominant category ────────────────────
    dominant_category, category_scores = get_user_category_profile(user_id)

    collab_n  = int(limit * 0.6) + 1
    content_n = limit - collab_n

    # ── Step 2: collaborative recs (category-filtered if dominant) ──
    collab = get_collaborative_recommendations(
        user_id, collab_n, category=dominant_category
    )

    # ── Step 3: content-based from most interacted product ──
    content = []
    top = (
        UserInteraction.objects
        .filter(user_id=user_id)
        .values('product_id', 'product__category_id')
        .annotate(cnt=Count('id'))
        .order_by('-cnt')
        .first()
    )

    if top:
        # If dominant category, pick most interacted product WITHIN that category
        if dominant_category:
            top_in_cat = (
                UserInteraction.objects
                .filter(user_id=user_id, product__category=dominant_category)
                .values('product_id')
                .annotate(cnt=Count('id'))
                .order_by('-cnt')
                .first()
            )
            source_pid = top_in_cat['product_id'] if top_in_cat else top['product_id']
        else:
            source_pid = top['product_id']

        content = get_content_based_recommendations(source_pid, content_n)

        # Filter content recs to dominant category too
        if dominant_category:
            content = [p for p in content if p.category_id == dominant_category.id]

    # ── Step 4: merge and fill ───────────────────────────────
    seen, result = set(), []
    for p in collab + content:
        if p.id not in seen:
            seen.add(p.id)
            result.append(p)

    if len(result) < limit:
        popular = get_popular_products(limit * 2, category=dominant_category)
        for p in popular:
            if p.id not in seen and len(result) < limit:
                seen.add(p.id)
                result.append(p)

    # Last resort — ignore category filter if still empty
    if not result:
        result = get_popular_products(limit)

    return result[:limit]