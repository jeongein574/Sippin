"""
Management command to populate the database with cafes from Google Places API
"""

from django.core.management.base import BaseCommand
from cafes.services import GooglePlacesService

class Command(BaseCommand):
    help = 'Populate database with cafes from Google Places API'

    def add_arguments(self, parser):
        parser.add_argument(
            '--lat',
            type=float,
            default=40.4406,
            help='Latitude for search center'
        )
        parser.add_argument(
            '--lng',
            type=float,
            default=-79.9959,
            help='Longitude for search center'
        )
        parser.add_argument(
            '--radius',
            type=int,
            default=5000,
            help='Search radius in meters (max 50000)'
        )

    def handle(self, *args, **options):
        lat = options['lat']
        lng = options['lng']
        radius = options['radius']

        self.stdout.write(
            self.style.SUCCESS(
                f'Searching for cafes near ({lat}, {lng}) within {radius}m...'
            )
        )

        # Search for cafes
        results = GooglePlacesService.search_nearby_cafes(lat, lng, radius)

        if not results:
            self.stdout.write(
                self.style.ERROR('No cafes found or API error occurred')
            )
            return

        self.stdout.write(
            self.style.SUCCESS(f'Found {len(results)} cafes from Google Places')
        )

        cafes_added = 0

        for place in results:
            try:
                # Save to database (without fetching details for now to save API calls)
                cafe = GooglePlacesService.save_cafe_from_google(place)
                
                if cafe:
                    cafes_added += 1
                    self.stdout.write(f'  ✓ {cafe.name}')
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'  ✗ Error: {e}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nDone! Added {cafes_added} cafes.'
            )
        )