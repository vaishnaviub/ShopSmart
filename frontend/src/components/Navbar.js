import React, { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

const styles = {
  nav: {
    background: 'rgba(13,13,13,0.92)',
    backdropFilter: 'blur(12px)',
    borderBottom: '1px solid #1e1e1e',
    position: 'sticky',
    top: 0,
    zIndex: 100,
    padding: '0 24px',
  },
  inner: {
    maxWidth: 1200,
    margin: '0 auto',
    height: 64,
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  logo: {
    fontFamily: 'var(--font-display)',
    fontSize: '1.4rem',
    color: 'var(--accent)',
    fontWeight: 700,
    letterSpacing: '-0.5px',
  },
  links: {
    display: 'flex',
    alignItems: 'center',
    gap: 8,
  },
  link: {
    padding: '6px 14px',
    borderRadius: 8,
    fontSize: 14,
    fontWeight: 500,
    color: 'var(--text-muted)',
    transition: 'color 0.2s, background 0.2s',
  },
  linkActive: {
    color: 'var(--text)',
    background: 'var(--bg3)',
  },
  btnPrimary: {
    padding: '7px 18px',
    borderRadius: 8,
    background: 'var(--accent)',
    color: '#000',
    fontWeight: 600,
    fontSize: 14,
    transition: 'opacity 0.2s',
  },
};

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const isActive = (path) =>
    location.pathname === path ? { ...styles.link, ...styles.linkActive } : styles.link;

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  return (
    <nav style={styles.nav}>
      <div style={styles.inner}>
        <Link to="/" style={styles.logo}>✦ ShopSmart</Link>
        <div style={styles.links}>
          <Link to="/" style={isActive('/')}>Home</Link>
          <Link to="/products" style={isActive('/products')}>Products</Link>
          {user ? (
            <>
              <span style={{ ...styles.link, color: 'var(--accent)', fontSize: 13 }}>
                Hi, {user.username}
              </span>
              <button onClick={handleLogout} style={{ ...styles.link, background: 'none', color: 'var(--text-muted)' }}>
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" style={isActive('/login')}>Login</Link>
              <Link to="/register" style={styles.btnPrimary}>Register</Link>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
