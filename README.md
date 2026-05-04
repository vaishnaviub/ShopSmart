# 🛍️ ShopSmart — E-Commerce Recommendation Engine

A full-stack recommendation system using **Django REST Framework**, **React**, **MySQL**, and a **scikit-learn ML engine** trained on CSV data.

---

## 🏗️ Project Structure

```
ecommerce_recommendation/
├── data/                         # CSV training datasets
│   ├── products.csv              ← 50 products across 5 categories
│   └── interactions.csv          ← 150 user-product interactions
│
├── models/                       # Trained .pkl model files (auto-generated)
│   ├── svd_model.pkl             ← SVD latent factors (collaborative)
│   ├── knn_model.pkl             ← KNN + TF-IDF (content-based)
│   └── product_features.pkl      ← Product metadata
│
├── backend/                      # Django REST API
│   ├── ecommerce/                # Project config (settings, urls)
│   ├── products/                 # Product & category models + API
│   │   └── management/commands/
│   │       ├── seed_data.py      ← Seed demo data
│   │       └── load_csv_data.py  ← Load CSV → MySQL
│   ├── users/                    # Auth, registration, interaction tracking
│   ├── recommendations/          # ML engine + API views
│   │   ├── ml_engine.py          ← Loads .pkl models, serves predictions
│   │   ├── train_model.py        ← Training script (SVD + KNN)
│   │   ├── views.py
│   │   └── management/commands/
│   │       └── train_model.py    ← Django command: python manage.py train_model
│   ├── manage.py
│   └── requirements.txt
│
├── frontend/                     # React 18 application
│   ├── src/
│   │   ├── pages/                # HomePage, ProductsPage, ProductDetailPage, Auth
│   │   ├── components/           # Navbar, ProductCard, ProductSection
│   │   ├── services/api.js       # Axios API calls
│   │   └── hooks/useAuth.js      # Auth context
│   └── package.json
│
└── database/schema.sql
```

---

## 🤖 ML Models

### Model 1 — SVD (Truncated Matrix Factorisation)
> Used for **collaborative filtering** — "users like you also liked..."

- Reads `data/interactions.csv`
- Builds a **user × product interaction matrix** (weighted: view=1, cart=2, purchase=5, rating=score)
- Applies **TruncatedSVD** (scikit-learn) to decompose into `k=10` latent factors
- At inference: dot-product of user latent vector × item latent vectors → ranked product list
- Saved as `models/svd_model.pkl`

### Model 2 — KNN on TF-IDF (Content-Based)
> Used for **"Similar Products"** on the product detail page

- Reads `data/products.csv`
- Builds a **TF-IDF matrix** from `name + category + description` (500 features)
- Fits a **KNN model** with cosine distance
- At inference: finds k nearest neighbours to the query product
- Saved as `models/knn_model.pkl`

### Fallback
If `.pkl` files don't exist yet (before training), the engine automatically falls back to:
- Content-based → **same category + similar price range** (DB query)
- Collaborative → **live cosine similarity** over the `UserInteraction` table

---

## ⚙️ Setup Instructions

### Prerequisites
- Python 3.10+, Node.js 18+, MySQL 8.0+

### Step 1 — MySQL

```sql
CREATE DATABASE ecommerce_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'ecom_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON ecommerce_db.* TO 'ecom_user'@'localhost';
FLUSH PRIVILEGES;
```

Update `backend/ecommerce/settings.py` with your DB credentials.

### Step 2 — Backend

```bash
cd backend

python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

pip install -r requirements.txt

python manage.py makemigrations
python manage.py migrate
```

### Step 3 — Load CSV Data into MySQL

```bash
python manage.py load_csv_data
```

This reads `data/products.csv` and `data/interactions.csv` and inserts them into MySQL.

### Step 4 — Train the ML Models

```bash
python manage.py train_model
```

Or run the training script directly:

```bash
python recommendations/train_model.py
```

This generates:
```
models/svd_model.pkl
models/knn_model.pkl
models/product_features.pkl
```

### Step 5 — Start the Server

```bash
python manage.py runserver
```

### Step 6 — Frontend

```bash
cd frontend
npm install
npm start
```

Open **http://localhost:3000**

---

## 🔄 Full Workflow Summary

```
data/products.csv  ──┐
                      ├──► load_csv_data ──► MySQL DB ──► Django API ──► React UI
data/interactions.csv ┘         │
                                 └──► train_model ──► models/*.pkl ──► ml_engine.py
```

---

## 🔗 API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/products/` | List all products (`?search=`, `?category=`, `?ordering=`) |
| GET | `/api/products/<id>/` | Product detail |
| GET | `/api/products/featured/` | Top-rated products |
| GET | `/api/recommendations/popular/` | Popularity-based |
| GET | `/api/recommendations/similar/<product_id>/` | KNN content-based |
| GET | `/api/recommendations/collaborative/<user_id>/` | SVD collaborative |
| GET | `/api/recommendations/for/<user_id>/` | Hybrid (60/40) |
| POST | `/api/users/register/` | Register |
| POST | `/api/users/login/` | Login |
| POST | `/api/users/interact/` | Track interaction |

---

## 🧪 Demo Accounts (after load_csv_data)

| Username | Password |
|----------|----------|
| csvuser1 | password123 |
| csvuser2 | password123 |
| csvuser3 | password123 |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 4.2 + Django REST Framework |
| ML — Collaborative | scikit-learn TruncatedSVD |
| ML — Content-Based | scikit-learn KNN + TF-IDF |
| Training Data | CSV (50 products, 150 interactions) |
| Database | MySQL 8.0 |
| Frontend | React 18 + React Router v6 + Axios |
"# ShopSmart" 
