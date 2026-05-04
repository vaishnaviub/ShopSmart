import React, { useEffect, useState } from 'react';
import { fetchProducts, fetchCategories } from '../services/api';
import ProductCard from '../components/ProductCard';

export default function ProductsPage() {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('');
  const [ordering, setOrdering] = useState('-created_at');

  useEffect(() => {
    fetchCategories().then(r => setCategories(r.data));
  }, []);

  useEffect(() => {
    setLoading(true);
    const params = {};
    if (search) params.search = search;
    if (category) params.category = category;
    if (ordering) params.ordering = ordering;

    fetchProducts(params)
      .then(r => setProducts(r.data.results || r.data))
      .finally(() => setLoading(false));
  }, [search, category, ordering]);

  return (
    <main>
      {/* Header */}
      <div style={{
        background: 'var(--bg2)',
        borderBottom: '1px solid var(--border)',
        padding: '36px 24px',
      }}>
        <div className="container">
          <h1 className="section-title">All Products</h1>
          <p style={{ color: 'var(--text-muted)', fontSize: 14 }}>Browse our full catalogue</p>
        </div>
      </div>

      <div className="container" style={{ paddingTop: 32 }}>
        {/* Filters */}
        <div style={{
          display: 'flex', gap: 12, flexWrap: 'wrap', marginBottom: 36,
          padding: '18px 20px',
          background: 'var(--bg2)',
          border: '1px solid var(--border)',
          borderRadius: 'var(--radius)',
        }}>
          <input
            type="text"
            placeholder="🔍  Search products..."
            value={search}
            onChange={e => setSearch(e.target.value)}
            style={{ flex: '1 1 200px', minWidth: 0 }}
          />
          <select
            value={category}
            onChange={e => setCategory(e.target.value)}
            style={{ flex: '0 1 160px' }}
          >
            <option value="">All Categories</option>
            {categories.map(c => (
              <option key={c.id} value={c.id}>{c.name}</option>
            ))}
          </select>
          <select
            value={ordering}
            onChange={e => setOrdering(e.target.value)}
            style={{ flex: '0 1 160px' }}
          >
            <option value="-created_at">Newest</option>
            <option value="price">Price: Low → High</option>
            <option value="-price">Price: High → Low</option>
            <option value="-rating">Top Rated</option>
          </select>
        </div>

        {loading ? (
          <div className="spinner" />
        ) : (
          <>
            <p style={{ color: 'var(--text-muted)', fontSize: 13, marginBottom: 20 }}>
              {products.length} product{products.length !== 1 ? 's' : ''} found
            </p>
            <div className="product-grid">
              {products.map((p, i) => (
                <ProductCard key={p.id} product={p} delay={i * 40} />
              ))}
            </div>
            {products.length === 0 && (
              <p style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '80px 0' }}>
                No products match your search.
              </p>
            )}
          </>
        )}
      </div>
    </main>
  );
}
