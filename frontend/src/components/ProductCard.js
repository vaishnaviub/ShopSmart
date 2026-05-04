import React from 'react';
import { Link } from 'react-router-dom';

const PLACEHOLDER = 'https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=400';

function StarRating({ rating }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
      {[1, 2, 3, 4, 5].map(i => (
        <span key={i} style={{ color: i <= Math.round(rating) ? '#e8c547' : '#333', fontSize: 12 }}>★</span>
      ))}
      <span style={{ color: '#888', fontSize: 12, marginLeft: 2 }}>{rating?.toFixed(1)}</span>
    </div>
  );
}

export default function ProductCard({ product, delay = 0 }) {
  return (
    <Link
      to={`/products/${product.id}`}
      style={{ textDecoration: 'none', animationDelay: `${delay}ms` }}
      className="fade-up"
    >
      <div style={{
        background: 'var(--card-bg)',
        border: '1px solid var(--border)',
        borderRadius: 'var(--radius)',
        overflow: 'hidden',
        transition: 'transform 0.2s, border-color 0.2s, box-shadow 0.2s',
        cursor: 'pointer',
      }}
        onMouseEnter={e => {
          e.currentTarget.style.transform = 'translateY(-4px)';
          e.currentTarget.style.borderColor = '#3a3a3a';
          e.currentTarget.style.boxShadow = '0 12px 32px rgba(0,0,0,0.6)';
        }}
        onMouseLeave={e => {
          e.currentTarget.style.transform = 'translateY(0)';
          e.currentTarget.style.borderColor = 'var(--border)';
          e.currentTarget.style.boxShadow = 'none';
        }}
      >
        <div style={{ position: 'relative', paddingTop: '68%', overflow: 'hidden', background: '#111' }}>
          <img
            src={product.image_url || PLACEHOLDER}
            alt={product.name}
            style={{
              position: 'absolute', top: 0, left: 0,
              width: '100%', height: '100%', objectFit: 'cover',
            }}
            onError={e => { e.target.src = PLACEHOLDER; }}
          />
          {product.category_name && (
            <span style={{
              position: 'absolute', top: 10, left: 10,
              background: 'rgba(0,0,0,0.75)', backdropFilter: 'blur(4px)',
              color: '#ccc', fontSize: 11, fontWeight: 500,
              padding: '3px 8px', borderRadius: 6,
            }}>
              {product.category_name}
            </span>
          )}
        </div>
        <div style={{ padding: '14px 16px 16px' }}>
          <p style={{ fontWeight: 600, fontSize: 14, color: 'var(--text)', marginBottom: 6, lineHeight: 1.4 }}>
            {product.name}
          </p>
          <StarRating rating={product.rating} />
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: 12 }}>
            <span style={{ fontFamily: 'var(--font-display)', fontSize: '1.15rem', color: 'var(--accent)', fontWeight: 700 }}>
              ₹{Number(product.price).toLocaleString('en-IN')}
            </span>
            <span style={{
              background: 'var(--bg3)', color: 'var(--text-muted)',
              fontSize: 11, padding: '3px 8px', borderRadius: 6,
            }}>
              {product.stock > 0 ? `${product.stock} left` : 'Out of stock'}
            </span>
          </div>
        </div>
      </div>
    </Link>
  );
}
