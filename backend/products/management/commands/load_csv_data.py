import os
import csv
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from products.models import Category, Product
from users.models import UserInteraction

BASE_DIR         = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DATA_DIR         = os.path.join(BASE_DIR, '..', 'data')
PRODUCTS_CSV     = os.path.join(DATA_DIR, 'products.csv')
INTERACTIONS_CSV = os.path.join(DATA_DIR, 'interactions.csv')


class Command(BaseCommand):
    help = 'Load products.csv and interactions.csv into MySQL database'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.MIGRATE_HEADING('\n📂  Loading CSV data into MySQL...\n'))

        self.stdout.write('  Loading products.csv...')
        cat_map     = {}
        product_map = {}

        with open(PRODUCTS_CSV, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                cat_name = row['category'].strip()
                if cat_name not in cat_map:
                    cat, _ = Category.objects.get_or_create(name=cat_name)
                    cat_map[cat_name] = cat

                product, _ = Product.objects.update_or_create(
                    id=int(row['product_id']),
                    defaults={
                        'name':         row['name'].strip(),
                        'description':  row['description'].strip(),
                        'price':        float(row['price']),
                        'category':     cat_map[cat_name],
                        'rating':       float(row['rating']),
                        'rating_count': int(row['rating_count']),
                        'stock':        50,
                        'image_url':    row.get('image_url', '').strip(),  # ← reads from CSV
                    }
                )
                product_map[int(row['product_id'])] = product

        self.stdout.write(self.style.SUCCESS(f'  ✓ {len(product_map)} products loaded'))

        self.stdout.write('  Loading interactions.csv...')
        user_map          = {}
        interaction_count = 0

        with open(INTERACTIONS_CSV, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                uid = int(row['user_id'])
                pid = int(row['product_id'])

                if uid not in user_map:
                    user, created = User.objects.get_or_create(
                        id=uid,
                        defaults={
                            'username': f'csvuser{uid}',
                            'email':    f'csvuser{uid}@example.com',
                        }
                    )
                    if created:
                        user.set_password('password123')
                        user.save()
                    user_map[uid] = user

                if pid not in product_map:
                    continue

                rating_val = None
                raw_rating = row.get('rating', '').strip()
                if raw_rating:
                    try:
                        rating_val = int(float(raw_rating))
                    except ValueError:
                        pass

                UserInteraction.objects.get_or_create(
                    user=user_map[uid],
                    product=product_map[pid],
                    interaction_type=row['interaction_type'].strip(),
                    defaults={'rating': rating_val}
                )
                interaction_count += 1

        self.stdout.write(self.style.SUCCESS(f'  ✓ {interaction_count} interactions loaded'))
        self.stdout.write(self.style.SUCCESS(f'  ✓ {len(user_map)} users created/found'))
        self.stdout.write(self.style.SUCCESS('\n✅  CSV data loaded into MySQL successfully!'))
        self.stdout.write('    Now run: python manage.py train_model')