import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { fetchProduct, fetchSimilar, trackInteraction } from '../services/api';
import { useAuth } from '../hooks/useAuth';
import ProductSection from '../components/ProductSection';

const PLACEHOLDER = 'https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=800';

export default function ProductDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const [product, setProduct]           = useState(null);
  const [similar, setSimilar]           = useState([]);
  const [loadingSimilar, setLoadingSimilar] = useState(true);
  const [loading, setLoading]           = useState(true);
  const [cartMsg, setCartMsg]           = useState('');
  const [purchaseMsg, setPurchaseMsg]   = useState('');
  const [tracked, setTracked]           = useState(false);

  useEffect(() => {
    setLoading(true);
    setCartMsg('');
    setPurchaseMsg('');

    fetchProduct(id)
      .then(r => {
        setProduct(r.data);
        if (user && !tracked) {
          trackInteraction({ user_id: user.id, product: id, interaction_type: 'view' })
            .catch(() => {});
          setTracked(true);
        }
      })
      .finally(() => setLoading(false));

    setLoadingSimilar(true);
    fetchSimilar(id, 8)
      .then(r => setSimilar(r.data.results))
      .finally(() => setLoadingSimilar(false));
  }, [id]);

  const handleCart = () => {
    if (!user) {
      setCartMsg('⚠️ Please login to add to cart.');
      return;
    }
    trackInteraction({ user_id: user.id, product: id, interaction_type: 'cart' })
      .catch(() => {});
    setCartMsg('✅ Added to cart! Interaction tracked.');
    setPurchaseMsg('');
  };

  const handlePurchase = () => {
    if (!user) {
      setPurchaseMsg('⚠️ Please login to purchase.');
      return;
    }
    trackInteraction({ user_id: user.id, product: id, interaction_type: 'purchase' })
      .catch(() => {});
    setPurchaseMsg('🎉 Purchase successful! Thank you for your order.');
    setCartMsg('');
  };

  const handleRating = (stars) => {
    if (!user) return;
    trackInteraction({
      user_id: user.id,
      product: id,
      interaction_type: 'rating',
      rating: stars,
    }).catch(() => {});
  };

  if (loading) return <div className="spinner" style={{ marginTop: 80 }} />;
  if (!product) return (
    <p style={{ textAlign: 'center', padding: 80, color: 'var(--text-muted)' }}>
      Product not found.
    </p>
  );

  return (
    <main>
      <div className="container" style={{ paddingTop: 40 }}>

        {/* Breadcrumb */}
        <div style={{
          color: 'var(--text-muted)', fontSize: 13, marginBottom: 28,
          display: 'flex', gap: 8, alignItems: 'center'
        }}>
          <Link to="/" style={{ color: 'var(--text-muted)' }}>Home</Link>
          <span>/</span>
          <Link to="/products" style={{ color: 'var(--text-muted)' }}>Products</Link>
          <span>/</span>
          <span style={{ color: 'var(--text)' }}>{product.name}</span>
        </div>

        {/* Product Detail Card */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: 48,
          marginBottom: 64,
          background: 'var(--bg2)',
          border: '1px solid var(--border)',
          borderRadius: 16,
          overflow: 'hidden',
        }}>
          {/* Image */}
          <div style={{ background: '#111', minHeight: 420, position: 'relative' }}>
            <img
              src={product.image_url || PLACEHOLDER}
              alt={product.name}
              style={{ width: '100%', height: '100%', objectFit: 'cover', minHeight: 420 }}
              onError={e => { e.target.src = PLACEHOLDER; }}
            />
            {product.stock === 0 && (
              <div style={{
                position: 'absolute', top: 16, left: 16,
                background: 'rgba(255,60,60,0.9)',
                color: '#fff', padding: '6px 14px',
                borderRadius: 8, fontWeight: 700, fontSize: 13,
              }}>
                Out of Stock
              </div>
            )}
          </div>

          {/* Info */}
          <div style={{
            padding: '40px 40px 40px 0',
            display: 'flex', flexDirection: 'column', gap: 18,
          }}>
            {product.category_name && (
              <span className="badge badge-blue">{product.category_name}</span>
            )}

            <h1 style={{ fontFamily: 'var(--font-display)', fontSize: '2rem', lineHeight: 1.2 }}>
              {product.name}
            </h1>

            {/* Star Rating Display */}
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <div style={{ display: 'flex', gap: 3 }}>
                {[1, 2, 3, 4, 5].map(i => (
                  <span key={i} style={{
                    color: i <= Math.round(product.rating) ? '#e8c547' : '#333',
                    fontSize: 20,
                  }}>★</span>
                ))}
              </div>
              <span style={{ color: 'var(--text-muted)', fontSize: 14 }}>
                {product.rating?.toFixed(1)} ({product.rating_count} reviews)
              </span>
            </div>

            <p style={{ color: 'var(--text-muted)', lineHeight: 1.7, fontSize: 15 }}>
              {product.description}
            </p>

            {/* Price */}
            <div style={{
              fontFamily: 'var(--font-display)',
              fontSize: '2.2rem',
              color: 'var(--accent)',
              fontWeight: 700,
            }}>
              ₹{Number(product.price).toLocaleString('en-IN')}
            </div>

            {/* Stock */}
            <div style={{ fontSize: 13, color: product.stock > 0 ? '#50dc8c' : '#ff6060' }}>
              {product.stock > 0 ? `✓ ${product.stock} items in stock` : '✗ Out of stock'}
            </div>

            {/* Action Buttons */}
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
              <button
                onClick={handleCart}
                disabled={product.stock === 0}
                style={{
                  flex: 1, minWidth: 140,
                  padding: '13px 20px',
                  background: 'var(--bg3)',
                  border: '1px solid var(--border)',
                  color: 'var(--text)',
                  borderRadius: 10,
                  fontWeight: 600,
                  fontSize: 15,
                  opacity: product.stock === 0 ? 0.5 : 1,
                  transition: 'border-color 0.2s',
                }}
                onMouseEnter={e => e.currentTarget.style.borderColor = '#555'}
                onMouseLeave={e => e.currentTarget.style.borderColor = 'var(--border)'}
              >
                🛒 Add to Cart
              </button>

              <button
                onClick={handlePurchase}
                disabled={product.stock === 0}
                style={{
                  flex: 1, minWidth: 140,
                  padding: '13px 20px',
                  background: product.stock === 0 ? '#333' : 'var(--accent)',
                  color: product.stock === 0 ? '#666' : '#000',
                  borderRadius: 10,
                  fontWeight: 700,
                  fontSize: 15,
                  opacity: product.stock === 0 ? 0.5 : 1,
                  transition: 'opacity 0.2s',
                }}
                onMouseEnter={e => { if (product.stock > 0) e.currentTarget.style.opacity = '0.85'; }}
                onMouseLeave={e => { if (product.stock > 0) e.currentTarget.style.opacity = '1'; }}
              >
                ⚡ Buy Now
              </button>
            </div>

            {/* Feedback messages */}
            {cartMsg && (
              <div style={{
                padding: '10px 14px', borderRadius: 8, fontSize: 13,
                background: cartMsg.startsWith('⚠️')
                  ? 'rgba(255,180,0,0.1)' : 'rgba(80,220,140,0.1)',
                border: `1px solid ${cartMsg.startsWith('⚠️') ? 'rgba(255,180,0,0.3)' : 'rgba(80,220,140,0.3)'}`,
                color: cartMsg.startsWith('⚠️') ? '#ffb400' : '#50dc8c',
              }}>
                {cartMsg}
              </div>
            )}
            {purchaseMsg && (
              <div style={{
                padding: '10px 14px', borderRadius: 8, fontSize: 13,
                background: purchaseMsg.startsWith('⚠️')
                  ? 'rgba(255,180,0,0.1)' : 'rgba(80,220,140,0.1)',
                border: `1px solid ${purchaseMsg.startsWith('⚠️') ? 'rgba(255,180,0,0.3)' : 'rgba(80,220,140,0.3)'}`,
                color: purchaseMsg.startsWith('⚠️') ? '#ffb400' : '#50dc8c',
              }}>
                {purchaseMsg}
              </div>
            )}

            {/* Rate this product */}
            {user && (
              <div style={{
                marginTop: 4,
                padding: '14px 16px',
                background: 'var(--bg3)',
                borderRadius: 10,
                border: '1px solid var(--border)',
              }}>
                <p style={{ fontSize: 13, color: 'var(--text-muted)', marginBottom: 8 }}>
                  Rate this product:
                </p>
                <div style={{ display: 'flex', gap: 6 }}>
                  {[1, 2, 3, 4, 5].map(star => (
                    <button
                      key={star}
                      onClick={() => handleRating(star)}
                      style={{
                        background: 'none',
                        border: 'none',
                        fontSize: 24,
                        cursor: 'pointer',
                        color: '#e8c547',
                        padding: '2px 4px',
                        transition: 'transform 0.1s',
                      }}
                      onMouseEnter={e => e.currentTarget.style.transform = 'scale(1.3)'}
                      onMouseLeave={e => e.currentTarget.style.transform = 'scale(1)'}
                      title={`Rate ${star} star${star > 1 ? 's' : ''}`}
                    >
                      ★
                    </button>
                  ))}
                </div>
                <p style={{ fontSize: 11, color: 'var(--text-dim)', marginTop: 6 }}>
                  Your rating improves future recommendations
                </p>
              </div>
            )}

            {!user && (
              <p style={{ color: 'var(--text-dim)', fontSize: 12 }}>
                ⚡{' '}
                <Link to="/login" style={{ color: 'var(--accent)' }}>Login</Link>
                {' '}to purchase, rate, and get personalised recommendations
              </p>
            )}
          </div>
        </div>

        {/* Similar Products */}
        <ProductSection
          title="Similar Products"
          subtitle="You might also like these"
          badge={{ label: '🎯 Content-Based AI', color: 'blue' }}
          products={similar}
          loading={loadingSimilar}
        />
      </div>
    </main>
  );
}