import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { fetchPopular, fetchHybrid } from '../services/api';
import ProductSection from '../components/ProductSection';

export default function HomePage() {
  const { user } = useAuth();
  const [popular, setPopular]               = useState([]);
  const [forYou, setForYou]                 = useState([]);
  const [dominantCategory, setDominantCat]  = useState(null);
  const [loadingPopular, setLoadingPopular] = useState(true);
  const [loadingForYou, setLoadingForYou]   = useState(false);

  useEffect(() => {
    fetchPopular(12)
      .then(r => setPopular(r.data.results))
      .finally(() => setLoadingPopular(false));
  }, []);

  useEffect(() => {
    if (user) {
      setLoadingForYou(true);
      fetchHybrid(user.id, 10)
        .then(r => {
          setForYou(r.data.results);
          setDominantCat(r.data.dominant_category || null);
        })
        .catch(() => setForYou([]))
        .finally(() => setLoadingForYou(false));
    }
  }, [user]);

  const forYouSubtitle = dominantCategory
    ? `Because you love ${dominantCategory} — showing top picks just for you`
    : 'Based on your browsing and purchase history';

  return (
    <main>
      {/* Hero */}
      <section style={{
        background: 'linear-gradient(135deg, #0d0d0d 0%, #1a1608 50%, #0d0d0d 100%)',
        borderBottom: '1px solid var(--border)',
        padding: '80px 24px',
        textAlign: 'center',
      }}>
        <div style={{ maxWidth: 680, margin: '0 auto' }}>
          <span className="badge badge-accent" style={{ marginBottom: 20 }}>
            ✦ AI-Powered Recommendations
          </span>
          <h1 style={{
            fontFamily: 'var(--font-display)',
            fontSize: 'clamp(2.2rem, 5vw, 3.5rem)',
            lineHeight: 1.15,
            color: 'var(--text)',
            marginBottom: 20,
          }}>
            Discover products<br />
            <span style={{ color: 'var(--accent)' }}>made for you</span>
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '1.05rem', marginBottom: 36, lineHeight: 1.7 }}>
            Our ML engine learns from your behaviour to surface the most relevant
            products — using collaborative filtering and content-based AI.
          </p>
          <div style={{ display: 'flex', gap: 12, justifyContent: 'center', flexWrap: 'wrap' }}>
            <Link to="/products" style={{
              padding: '13px 32px',
              background: 'var(--accent)',
              color: '#000',
              borderRadius: 10,
              fontWeight: 700,
              fontSize: 15,
            }}>
              Shop Now
            </Link>
            {!user && (
              <Link to="/register" style={{
                padding: '13px 32px',
                background: 'transparent',
                border: '1px solid var(--border)',
                color: 'var(--text)',
                borderRadius: 10,
                fontWeight: 500,
                fontSize: 15,
              }}>
                Create Account
              </Link>
            )}
          </div>
        </div>
      </section>

      {/* Stats Bar */}
      <div style={{
        background: 'var(--bg2)',
        borderBottom: '1px solid var(--border)',
        padding: '20px 24px',
      }}>
        <div style={{
          maxWidth: 1200, margin: '0 auto',
          display: 'flex', gap: 40, flexWrap: 'wrap', justifyContent: 'center',
        }}>
          {[
            ['50+', 'Products'],
            ['3', 'ML Algorithms'],
            ['5', 'Categories'],
            ['Real-time', 'Recommendations'],
          ].map(([val, label]) => (
            <div key={label} style={{ textAlign: 'center' }}>
              <div style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', color: 'var(--accent)' }}>
                {val}
              </div>
              <div style={{ color: 'var(--text-muted)', fontSize: 12, textTransform: 'uppercase', letterSpacing: 1 }}>
                {label}
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="container" style={{ paddingTop: 56 }}>

        {/* Personalised section — only shown when logged in */}
        {user && (
          <ProductSection
            title={
              dominantCategory
                ? `Top Picks in ${dominantCategory}`
                : 'Picked For You'
            }
            subtitle={forYouSubtitle}
            badge={{ label: '🤖 AI Personalised', color: 'accent' }}
            products={forYou}
            loading={loadingForYou}
          />
        )}

        <ProductSection
          title="Trending Now"
          subtitle="Most popular products by ratings and interactions"
          badge={{ label: '🔥 Popular', color: 'green' }}
          products={popular}
          loading={loadingPopular}
        />
      </div>
    </main>
  );
}