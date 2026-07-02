from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.accounts.models import CustomUser


class Command(BaseCommand):
    help = 'Create a superuser with predefined credentials for development'

    def handle(self, *args, **options):
        email = 'admin@vtech.com'
        password = 'admin123'

        if not CustomUser.objects.filter(email=email).exists():
            CustomUser.objects.create_superuser(
                email=email,
                password=password,
                full_name='Admin',
                date_joined=timezone.now(),
            )
            self.stdout.write(self.style.SUCCESS(f'Superuser created: {email} / {password}'))
        else:
            self.stdout.write(self.style.WARNING(f'Superuser already exists: {email}'))
