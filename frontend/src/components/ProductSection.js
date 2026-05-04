import React from 'react';
import ProductCard from './ProductCard';

export default function ProductSection({ title, subtitle, badge, products, loading }) {
  return (
    <section style={{ marginBottom: 56 }}>
      <div style={{ marginBottom: 24 }}>
        {badge && <span className={`badge badge-${badge.color}`} style={{ marginBottom: 10 }}>{badge.label}</span>}
        <h2 className="section-title">{title}</h2>
        {subtitle && <p className="section-sub">{subtitle}</p>}
      </div>
      {loading ? (
        <div className="spinner" />
      ) : products.length === 0 ? (
        <p style={{ color: 'var(--text-muted)', padding: '40px 0', textAlign: 'center' }}>
          No products found.
        </p>
      ) : (
        <div className="product-grid">
          {products.map((p, i) => (
            <ProductCard key={p.id} product={p} delay={i * 60} />
          ))}
        </div>
      )}
    </section>
  );
}
