"""
ML Training Script — ShopSmart Recommendation Engine
=====================================================
Trains two models from CSV data and saves them as .pkl files:

1. SVD (Truncated SVD / Matrix Factorization)
   - Decomposes the user-item interaction matrix into latent factors
   - Used for: personalised user recommendations

2. KNN (K-Nearest Neighbours on TF-IDF product features)
   - Vectorises product name + category + description
   - Used for: "similar products" content-based recommendations

Run:
    python train_model.py
    (from the project root or backend/ directory)

Output:
    models/svd_model.pkl       — SVD matrices + user/product index maps
    models/knn_model.pkl       — KNN model + product TF-IDF matrix
    models/product_features.pkl — Product feature metadata
"""
import os
import pickle
import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.neighbors import NearestNeighbors
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

# ── Paths ─────────────────────────────────────────────────────────────────────
# train_model.py lives at: backend/recommendations/train_model.py
# data/ lives at:          ecommerce_recommendation/data/
# models/ lives at:        ecommerce_recommendation/models/

RECOMMENDATIONS_DIR = os.path.dirname(os.path.abspath(__file__))  # backend/recommendations/
BACKEND_DIR         = os.path.dirname(RECOMMENDATIONS_DIR)         # backend/
PROJECT_DIR         = os.path.dirname(BACKEND_DIR)                 # ecommerce_recommendation/

DATA_DIR    = os.path.join(PROJECT_DIR, 'data')
MODELS_DIR  = os.path.join(PROJECT_DIR, 'models')
os.makedirs(MODELS_DIR, exist_ok=True)

PRODUCTS_CSV     = os.path.join(DATA_DIR, 'products.csv')
INTERACTIONS_CSV = os.path.join(DATA_DIR, 'interactions.csv')

SVD_MODEL_PATH      = os.path.join(MODELS_DIR, 'svd_model.pkl')
KNN_MODEL_PATH      = os.path.join(MODELS_DIR, 'knn_model.pkl')
FEATURES_MODEL_PATH = os.path.join(MODELS_DIR, 'product_features.pkl')


# ── Interaction weights ───────────────────────────────────────────────────────
INTERACTION_WEIGHTS = {'view': 1, 'cart': 2, 'purchase': 5, 'rating': 1}


def load_data():
    print("📂  Loading CSV data...")
    products = pd.read_csv(
        PRODUCTS_CSV,
        quotechar='"',
        skipinitialspace=True,
        on_bad_lines='skip',
        engine='python'
    )
    interactions = pd.read_csv(
        INTERACTIONS_CSV,
        quotechar='"',
        skipinitialspace=True,
        on_bad_lines='skip',
        engine='python'
    )
    print(f"    ✓ {len(products)} products loaded")
    print(f"    ✓ {len(interactions)} interactions loaded")
    return products, interactions


def build_interaction_matrix(interactions):
    """
    Build a user × product matrix where each cell is a weighted interaction score.
    For 'rating' interactions the cell value = the actual rating (1-5).
    """
    print("\n🔢  Building user-item interaction matrix...")

    def compute_score(row):
        if row['interaction_type'] == 'rating' and not pd.isna(row['rating']):
            return float(row['rating'])
        return INTERACTION_WEIGHTS.get(row['interaction_type'], 1)

    interactions = interactions.copy()
    interactions['score'] = interactions.apply(compute_score, axis=1)

    # Aggregate multiple interactions for the same (user, product)
    agg = interactions.groupby(['user_id', 'product_id'])['score'].sum().reset_index()

    users    = sorted(agg['user_id'].unique())
    products = sorted(agg['product_id'].unique())
    user_idx    = {u: i for i, u in enumerate(users)}
    product_idx = {p: i for i, p in enumerate(products)}

    matrix = np.zeros((len(users), len(products)), dtype=np.float32)
    for _, row in agg.iterrows():
        ui = user_idx[row['user_id']]
        pi = product_idx[row['product_id']]
        matrix[ui][pi] = row['score']

    print(f"    ✓ Matrix shape: {matrix.shape}  ({len(users)} users × {len(products)} products)")
    return matrix, user_idx, product_idx, users, products


def train_svd(matrix, n_components=10):
    """
    Truncated SVD (matrix factorisation) to learn latent user and item factors.
    n_components = number of latent dimensions (keep low for small datasets).
    """
    print(f"\n🤖  Training SVD (n_components={n_components})...")
    n_components = min(n_components, min(matrix.shape) - 1)
    svd = TruncatedSVD(n_components=n_components, random_state=42)
    user_factors = svd.fit_transform(matrix)          # shape: (users, k)
    item_factors = svd.components_.T                  # shape: (products, k)

    # Normalise for cosine-similarity dot product
    user_factors_norm = normalize(user_factors)
    item_factors_norm = normalize(item_factors)

    explained = svd.explained_variance_ratio_.sum()
    print(f"    ✓ Explained variance: {explained:.1%}")
    print(f"    ✓ User factors: {user_factors.shape}, Item factors: {item_factors.shape}")
    return svd, user_factors_norm, item_factors_norm


def train_knn(products_df):
    """
    KNN on TF-IDF product features for content-based 'similar products'.
    Feature string = name + category + description.
    """
    print("\n🔍  Training KNN content-based model...")
    products_df = products_df.copy()
    products_df['features'] = (
        products_df['name'].fillna('') + ' ' +
        products_df['category'].fillna('') + ' ' +
        products_df['category'].fillna('') + ' ' +   # doubled for higher weight
        products_df['description'].fillna('')
    )

    tfidf = TfidfVectorizer(stop_words='english', max_features=500)
    tfidf_matrix = tfidf.fit_transform(products_df['features'])

    knn = NearestNeighbors(metric='cosine', algorithm='brute', n_neighbors=11)
    knn.fit(tfidf_matrix)

    product_id_to_idx = {pid: i for i, pid in enumerate(products_df['product_id'])}
    idx_to_product_id = {i: pid for pid, i in product_id_to_idx.items()}

    print(f"    ✓ TF-IDF matrix: {tfidf_matrix.shape}")
    print(f"    ✓ KNN fitted on {len(products_df)} products")
    return knn, tfidf, tfidf_matrix, product_id_to_idx, idx_to_product_id


def save_models(svd_payload, knn_payload, features_payload):
    print("\n💾  Saving models...")

    with open(SVD_MODEL_PATH, 'wb') as f:
        pickle.dump(svd_payload, f)
    print(f"    ✓ SVD model  → {SVD_MODEL_PATH}")

    with open(KNN_MODEL_PATH, 'wb') as f:
        pickle.dump(knn_payload, f)
    print(f"    ✓ KNN model  → {KNN_MODEL_PATH}")

    with open(FEATURES_MODEL_PATH, 'wb') as f:
        pickle.dump(features_payload, f)
    print(f"    ✓ Features   → {FEATURES_MODEL_PATH}")


def evaluate_svd(user_factors, item_factors, matrix, user_idx, product_idx):
    """
    Quick sanity check: for user 0 show top-5 recommended product IDs.
    """
    print("\n📊  Quick evaluation (User 0 top-5 SVD recommendations):")
    scores = user_factors[0] @ item_factors.T          # dot product → similarity
    top5_idx = np.argsort(scores)[::-1][:5]
    idx_to_product = {v: k for k, v in product_idx.items()}
    for rank, idx in enumerate(top5_idx, 1):
        pid = idx_to_product.get(idx, '?')
        print(f"    {rank}. product_id={pid}  score={scores[idx]:.4f}")


def main():
    print("=" * 55)
    print("  ShopSmart ML Training Script")
    print("=" * 55)

    products, interactions = load_data()

    # ── SVD (collaborative) ─────────────────────────────────
    matrix, user_idx, product_idx, users, products_list = build_interaction_matrix(interactions)
    svd, user_factors, item_factors = train_svd(matrix, n_components=10)

    svd_payload = {
        'svd':          svd,
        'user_factors': user_factors,
        'item_factors': item_factors,
        'user_idx':     user_idx,
        'product_idx':  product_idx,
        'users':        users,
        'products':     products_list,
        'matrix':       matrix,
    }

    # ── KNN (content-based) ──────────────────────────────────
    knn, tfidf, tfidf_matrix, pid_to_idx, idx_to_pid = train_knn(products)

    knn_payload = {
        'knn':          knn,
        'tfidf':        tfidf,
        'tfidf_matrix': tfidf_matrix,
        'pid_to_idx':   pid_to_idx,
        'idx_to_pid':   idx_to_pid,
    }

    # ── Product features (for reference) ────────────────────
    features_payload = {
        'products_df': products,
    }

    save_models(svd_payload, knn_payload, features_payload)
    evaluate_svd(user_factors, item_factors, matrix, user_idx, product_idx)

    print("\n✅  Training complete! Models saved to /models/")
    print("    Now run:  python manage.py runserver")
    print("=" * 55)


if __name__ == '__main__':
    main()
