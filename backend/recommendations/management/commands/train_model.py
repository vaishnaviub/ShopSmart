import os
import sys
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Train ML recommendation models from CSV data and save as .pkl files'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.MIGRATE_HEADING('\n🤖  Starting ML Training...\n'))

        # Go up from: recommendations/management/commands/ → recommendations/
        commands_dir       = os.path.dirname(os.path.abspath(__file__))   # commands/
        management_dir     = os.path.dirname(commands_dir)                # management/
        recommendations_dir = os.path.dirname(management_dir)             # recommendations/

        train_script = os.path.join(recommendations_dir, 'train_model.py')

        self.stdout.write(f'    Looking for: {train_script}')

        if not os.path.exists(train_script):
            self.stdout.write(self.style.ERROR(f'train_model.py not found at {train_script}'))
            return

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