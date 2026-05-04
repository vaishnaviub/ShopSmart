"""
Management command to train ML models from CSV data.
Run: python manage.py train_model
"""
import os
import sys
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Train ML recommendation models from CSV data and save as .pkl files'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.MIGRATE_HEADING('\n🤖  Starting ML Training...\n'))

        # Add backend root to path so train_model.py can be imported
        backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        train_script = os.path.join(backend_dir, 'recommendations', 'train_model.py')

        if not os.path.exists(train_script):
            self.stdout.write(self.style.ERROR(f'train_model.py not found at {train_script}'))
            return

        # Run as a subprocess to avoid Django context conflicts
        import subprocess
        result = subprocess.run(
            [sys.executable, train_script],
            capture_output=False,
            text=True
        )

        if result.returncode == 0:
            self.stdout.write(self.style.SUCCESS('\n✅  Models trained and saved successfully!'))
            self.stdout.write('    Restart the server to load new models.')
        else:
            self.stdout.write(self.style.ERROR('\n❌  Training failed. Check output above.'))
