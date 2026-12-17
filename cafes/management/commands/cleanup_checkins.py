"""
Management command to clean up check-ins older than 2 hours

Usage:
    python manage.py cleanup_checkins
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from cafes.models import CheckIn

class Command(BaseCommand):
    help = 'Delete check-ins older than 2 hours'

    def handle(self, *args, **options):
        two_hours_ago = timezone.now() - timedelta(hours=2)
        
        # Find old check-ins
        old_checkins = CheckIn.objects.filter(timestamp__lt=two_hours_ago)
        count = old_checkins.count()
        
        # Delete them
        old_checkins.delete()
        
        self.stdout.write(
            self.style.SUCCESS(f'Cleaned up {count} check-ins older than 2 hours')
        )