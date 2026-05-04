-- ============================================================
-- ShopSmart E-Commerce Recommendation Engine
-- MySQL Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS ecommerce_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ecommerce_db;

-- Django will auto-create all tables via migrations.
-- Run: python manage.py makemigrations && python manage.py migrate
-- Then seed: python manage.py seed_data

-- ============================================================
-- REFERENCE: Expected tables after migrations
-- ============================================================

-- auth_user            (Django built-in users)
-- products_category    (Product categories)
-- products_product     (Product catalogue)
-- users_userprofile    (Extended user info)
-- users_userinteraction (Tracks view/cart/purchase/rating)

-- Example: manual category insert
-- INSERT INTO products_category (name, description) VALUES
--   ('Electronics', 'Gadgets and devices'),
--   ('Clothing', 'Fashion items'),
--   ('Books', 'All kinds of books'),
--   ('Home & Kitchen', 'Home appliances'),
--   ('Sports', 'Fitness and sports gear');
