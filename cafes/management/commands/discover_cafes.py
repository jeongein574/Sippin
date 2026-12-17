"""
Management command to discover and add cafes from Google Places
Place in: cafes/management/commands/discover_cafes.py

Usage:
    python manage.py discover_cafes --lat=40.4406 --lng=-79.9959
    python manage.py discover_cafes --location="Pittsburgh, PA"
    python manage.py discover_cafes --location="Oakland, Pittsburgh"
"""

from django.core.management.base import BaseCommand
from cafes.models import Cafe
from cafes.google_places_service import google_places_service
from cafes.ai_service import recommendation_service
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Discover cafes near a location using Google Places API'

    def add_arguments(self, parser):
        parser.add_argument(
            '--lat',
            type=float,
            help='Latitude',
        )
        parser.add_argument(
            '--lng',
            type=float,
            help='Longitude',
        )
        parser.add_argument(
            '--location',
            type=str,
            help='Location name (e.g., "Pittsburgh, PA")',
        )
        parser.add_argument(
            '--radius',
            type=int,
            default=5000,
            help='Search radius in meters (default: 5000)',
        )
        parser.add_argument(
            '--generate-vibes',
            action='store_true',
            help='Generate AI vibe summaries for discovered cafes',
        )

    def handle(self, *args, **options):
        # Get location
        lat = options.get('lat')
        lng = options.get('lng')
        location_name = options.get('location')
        radius = options.get('radius', 5000)
        
        # Convert location name to coordinates if provided
        if location_name and not (lat and lng):
            self.stdout.write(f"Looking up coordinates for: {location_name}")
            # You could use Google Geocoding API here
            # For now, default to Pittsburgh
            if "pittsburgh" in location_name.lower():
                lat = 40.4406
                lng = -79.9959
                self.stdout.write(f"Using Pittsburgh coordinates: {lat}, {lng}")
            else:
                self.stdout.write(self.style.ERROR("Location geocoding not implemented. Please use --lat and --lng"))
                return
        
        if not lat or not lng:
            self.stdout.write(self.style.ERROR("Please provide either --lat/--lng or --location"))
            return
        
        self.stdout.write(f"Searching for cafes near ({lat}, {lng}) within {radius}m radius...")
        
        # Search for nearby cafes
        places_results = google_places_service.search_nearby_cafes(
            latitude=lat,
            longitude=lng,
            radius=radius
        )
        
        if not places_results:
            self.stdout.write(self.style.WARNING("No cafes found"))
            return
        
        self.stdout.write(f"Found {len(places_results)} cafes from Google Places\n")
        
        # Get or create cafes
        created_count = 0
        existing_count = 0
        failed_count = 0
        
        for place_data in places_results:
            try:
                cafe, created = google_places_service.get_or_create_cafe_from_place_data(
                    place_data=place_data,
                    cafe_model=Cafe
                )
                
                if cafe:
                    if created:
                        created_count += 1
                        self.stdout.write(
                            self.style.SUCCESS(f"  ✓ Created: {cafe.name}")
                        )
                        self.stdout.write(
                            f"    {cafe.address} | {cafe.google_rating}⭐"
                        )
                    else:
                        existing_count += 1
                        self.stdout.write(
                            f"  - Already exists: {cafe.name}"
                        )
                else:
                    failed_count += 1
                    self.stdout.write(
                        self.style.WARNING(f"  ⚠ Failed to create cafe")
                    )
                    
            except Exception as e:
                failed_count += 1
                self.stdout.write(
                    self.style.ERROR(f"  ✗ Error: {str(e)}")
                )
        
        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS(
            f"Summary: {created_count} created, {existing_count} existing, {failed_count} failed"
        ))
        
        # Generate vibe summaries if requested
        if options.get('generate_vibes') and created_count > 0:
            self.stdout.write("\n" + self.style.WARNING("Generating AI vibe summaries..."))
            
            new_cafes = Cafe.objects.filter(
                latitude__isnull=False,
                longitude__isnull=False
            ).order_by('-id')[:created_count]
            
            for cafe in new_cafes:
                try:
                    # Get Google reviews
                    google_reviews = google_places_service.get_reviews(cafe.google_place_id)
                    
                    # Generate vibe summary
                    vibe = recommendation_service.get_cafe_vibe_summary(
                        cafe=cafe,
                        reviews=cafe.reviews.all()[:10],
                        google_reviews=google_reviews
                    )
                    
                    # Show preview
                    preview = vibe[:80] + "..." if len(vibe) > 80 else vibe
                    self.stdout.write(f"  ✓ {cafe.name}")
                    self.stdout.write(f"    {preview}")
                    
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f"  ✗ {cafe.name}: {str(e)}")
                    )
        
        self.stdout.write("\n" + self.style.SUCCESS("✅ Done!"))


# Example usage:
# python manage.py discover_cafes --lat=40.4406 --lng=-79.9959 --generate-vibes
# python manage.py discover_cafes --location="Pittsburgh, PA" --radius=3000