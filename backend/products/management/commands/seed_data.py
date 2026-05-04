"""
Management command to seed the database with sample data.
Run: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from products.models import Category, Product
from users.models import UserInteraction
import random


CATEGORIES = [
    ('Electronics', 'Gadgets, phones, laptops and accessories'),
    ('Clothing', 'Fashion for men and women'),
    ('Books', 'Fiction, non-fiction, technical books'),
    ('Home & Kitchen', 'Appliances, furniture and decor'),
    ('Sports', 'Fitness equipment and sportswear'),
]

PRODUCTS = [
    # Electronics
    ('Wireless Earbuds Pro', 'High-quality wireless earbuds with ANC', 2999, 'Electronics', 4.5, 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=400'),
    ('Smartphone X12', 'Latest flagship smartphone with 5G', 49999, 'Electronics', 4.3, 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400'),
    ('Laptop UltraBook', 'Lightweight laptop with 16GB RAM', 64999, 'Electronics', 4.6, 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400'),
    ('Smart Watch Series 5', 'Fitness tracking smartwatch', 8999, 'Electronics', 4.2, 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400'),
    ('Bluetooth Speaker', 'Portable waterproof speaker', 3499, 'Electronics', 4.4, 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400'),
    ('4K Monitor', '27-inch 4K display for professionals', 24999, 'Electronics', 4.7, 'https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=400'),
    # Clothing
    ('Classic White Tee', '100% cotton premium T-shirt', 499, 'Clothing', 4.1, 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400'),
    ('Slim Fit Jeans', 'Stretch denim slim-fit jeans', 1499, 'Clothing', 4.0, 'https://images.unsplash.com/photo-1542272604-787c3835535d?w=400'),
    ('Winter Jacket', 'Insulated waterproof jacket', 3999, 'Clothing', 4.5, 'https://images.unsplash.com/photo-1539533018447-63fcce2678e3?w=400'),
    ('Running Shoes', 'Lightweight cushioned running shoes', 2999, 'Clothing', 4.6, 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400'),
    # Books
    ('Python Mastery', 'Complete guide to Python programming', 599, 'Books', 4.8, 'https://images.unsplash.com/photo-1515879218367-8466d910aaa4?w=400'),
    ('The Lean Startup', 'Build a successful startup from scratch', 449, 'Books', 4.7, 'https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=400'),
    ('Atomic Habits', 'Tiny changes, remarkable results', 399, 'Books', 4.9, 'https://images.unsplash.com/photo-1592496431122-2349e0fbc666?w=400'),
    ('Deep Work', 'Rules for focused success', 349, 'Books', 4.6, 'https://images.unsplash.com/photo-1512820790803-83ca734da794?w=400'),
    # Home & Kitchen
    ('Coffee Maker Deluxe', 'Programmable coffee maker', 4999, 'Home & Kitchen', 4.3, 'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=400'),
    ('Air Purifier', 'HEPA air purifier for large rooms', 7999, 'Home & Kitchen', 4.4, 'https://images.unsplash.com/photo-1585771724684-38269d6639fd?w=400'),
    ('Stand Mixer', 'Professional kitchen stand mixer', 12999, 'Home & Kitchen', 4.5, 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=400'),
    # Sports
    ('Yoga Mat Premium', 'Non-slip thick yoga mat', 999, 'Sports', 4.4, 'https://images.unsplash.com/photo-1601925228046-d45f1e9e4bc5?w=400'),
    ('Resistance Bands Set', 'Set of 5 resistance bands', 699, 'Sports', 4.3, 'https://images.unsplash.com/photo-1598289431512-b97b0917affc?w=400'),
    ('Dumbbells Pair', 'Adjustable dumbbell set 5-25kg', 5999, 'Sports', 4.6, 'https://images.unsplash.com/photo-1526506118085-60ce8714f8c5?w=400'),
]


class Command(BaseCommand):
    help = 'Seeds the database with sample products and users'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding categories...')
        cat_map = {}
        for name, desc in CATEGORIES:
            cat, _ = Category.objects.get_or_create(name=name, defaults={'description': desc})
            cat_map[name] = cat

        self.stdout.write('Seeding products...')
        product_list = []
        for name, desc, price, cat_name, rating, img in PRODUCTS:
            p, _ = Product.objects.get_or_create(
                name=name,
                defaults={
                    'description': desc,
                    'price': price,
                    'category': cat_map[cat_name],
                    'rating': rating,
                    'rating_count': random.randint(50, 500),
                    'stock': random.randint(10, 100),
                    'image_url': img,
                }
            )
            product_list.append(p)

        self.stdout.write('Seeding users and interactions...')
        users = []
        for i in range(1, 6):
            u, created = User.objects.get_or_create(
                username=f'user{i}',
                defaults={'email': f'user{i}@example.com'}
            )
            if created:
                u.set_password('password123')
                u.save()
            users.append(u)

        interaction_types = ['view', 'cart', 'purchase', 'rating']
        for user in users:
            sample_products = random.sample(product_list, min(8, len(product_list)))
            for product in sample_products:
                itype = random.choice(interaction_types)
                rating_val = random.randint(3, 5) if itype == 'rating' else None
                UserInteraction.objects.get_or_create(
                    user=user,
                    product=product,
                    interaction_type=itype,
                    defaults={'rating': rating_val}
                )

        self.stdout.write(self.style.SUCCESS('✅ Database seeded successfully!'))
        self.stdout.write('Test users: user1/password123 ... user5/password123')
