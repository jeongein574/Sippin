"""
Management command to update cafe data from Google
Place in: cafes/management/commands/update_google_data.py
"""

from django.core.management.base import BaseCommand
from django.db.models import Q
from cafes.models import Cafe
from cafes.google_places_service import google_places_service  # FIXED: Direct import from cafes
from cafes.ai_service import recommendation_service  # FIXED: Direct import from cafes
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Update Google data and generate AI vibe summaries for cafes'

    def add_arguments(self, parser):
        parser.add_argument(
            '--find-place-ids',
            action='store_true',
            help='Find and set Google Place IDs for cafes that are missing them',
        )
        parser.add_argument(
            '--update-reviews',
            action='store_true',
            help='Fetch latest reviews from Google',
        )
        parser.add_argument(
            '--generate-vibes',
            action='store_true',
            help='Generate AI vibe summaries',
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Run all updates',
        )
        parser.add_argument(
            '--cafe-id',
            type=int,
            help='Update only a specific cafe by ID',
        )

    def handle(self, *args, **options):
        # Get cafes to update
        if options['cafe_id']:
            cafes = Cafe.objects.filter(id=options['cafe_id'])
            if not cafes.exists():
                self.stdout.write(self.style.ERROR(f"Cafe with ID {options['cafe_id']} not found"))
                return
        else:
            cafes = Cafe.objects.all()
        
        self.stdout.write(f"Found {cafes.count()} cafes to process\n")
        
        # Step 1: Find Place IDs
        if options['find_place_ids'] or options['all']:
            self.stdout.write(self.style.WARNING("Step 1: Finding Google Place IDs..."))
            cafes_without_place_id = cafes.filter(
                Q(google_place_id__isnull=True) | 
                Q(google_place_id='') |
                Q(google_place_id__startswith='manual_') |  
                Q(google_place_id__startswith='temp_')      
            )
            
            if cafes_without_place_id.exists():
                self.stdout.write(f"Processing {cafes_without_place_id.count()} cafes without Place IDs...")
                stats = google_places_service.bulk_update_place_ids(cafes_without_place_id)
                
                self.stdout.write(self.style.SUCCESS(
                    f"✓ Updated: {stats['updated']}, "
                    f"Failed: {stats['failed']}, "
                    f"Skipped: {stats['skipped']}"
                ))
            else:
                self.stdout.write(self.style.SUCCESS("✓ All cafes already have Place IDs"))
            
            self.stdout.write("")
        
        # Step 2: Update reviews and ratings
        if options['update_reviews'] or options['all']:
            self.stdout.write(self.style.WARNING("Step 2: Updating reviews and ratings from Google..."))
            
            cafes_with_place_id = cafes.exclude(
                Q(google_place_id__isnull=True) | Q(google_place_id='')
            )
            
            updated = 0
            failed = 0
            
            for cafe in cafes_with_place_id:
                try:
                    # Get place details
                    place_data = google_places_service.get_place_details(cafe.google_place_id)
                    
                    if place_data:
                        # Update rating
                        cafe.google_rating = place_data.get('rating')
                        cafe.save(update_fields=['google_rating'])
                        
                        reviews_count = len(place_data.get('reviews', []))
                        
                        self.stdout.write(
                            f"  ✓ {cafe.name}: {cafe.google_rating}⭐ "
                            f"({reviews_count} reviews)"
                        )
                        updated += 1
                    else:
                        self.stdout.write(
                            self.style.WARNING(f"  ⚠ {cafe.name}: No data returned")
                        )
                        failed += 1
                        
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f"  ✗ {cafe.name}: {str(e)}")
                    )
                    failed += 1
            
            self.stdout.write(self.style.SUCCESS(
                f"\n✓ Updated {updated} cafes, {failed} failed"
            ))
            self.stdout.write("")
        
        # Step 3: Generate AI vibe summaries
        if options['generate_vibes'] or options['all']:
            self.stdout.write(self.style.WARNING("Step 3: Generating AI vibe summaries..."))
            
            cafes_with_place_id = cafes.exclude(
                Q(google_place_id__isnull=True) | Q(google_place_id='')
            )
            
            generated = 0
            failed = 0
            
            for cafe in cafes_with_place_id:
                try:
                    # Get Google reviews
                    google_reviews = google_places_service.get_reviews(cafe.google_place_id)
                    
                    # Get user reviews
                    user_reviews = cafe.reviews.all()[:10]
                    
                    # Generate vibe summary
                    vibe = recommendation_service.get_cafe_vibe_summary(
                        cafe=cafe,
                        reviews=user_reviews,
                        google_reviews=google_reviews
                    )
                    
                    # Show preview
                    preview = vibe[:80] + "..." if len(vibe) > 80 else vibe
                    self.stdout.write(f"  ✓ {cafe.name}")
                    self.stdout.write(f"    {preview}")
                    
                    generated += 1
                    
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f"  ✗ {cafe.name}: {str(e)}")
                    )
                    failed += 1
            
            self.stdout.write(self.style.SUCCESS(
                f"\n✓ Generated {generated} summaries, {failed} failed"
            ))
        
        self.stdout.write(self.style.SUCCESS("\n✅ All done!"))


# Example usage:
# python manage.py update_google_data --all
# python manage.py update_google_data --find-place-ids
# python manage.py update_google_data --generate-vibes --cafe-id=5