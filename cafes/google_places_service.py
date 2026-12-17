"""
Google Places Service for Sippin
Fetches cafe data and reviews from Google Places API
"""

import googlemaps
from django.conf import settings
from django.core.cache import cache
import logging

logger = logging.getLogger(__name__)


class GooglePlacesService:
    """Service for fetching data from Google Places API"""
    
    def __init__(self):
        """Initialize Google Maps client"""
        api_key = getattr(settings, 'GOOGLE_MAPS_API_KEY', None)
        if not api_key:
            logger.warning("GOOGLE_MAPS_API_KEY not found in settings")
            self.client = None
        else:
            self.client = googlemaps.Client(key=api_key)
    
    def get_place_details(self, place_id):
        """
        Get detailed place information including reviews
        
        Args:
            place_id: Google Place ID (e.g., "ChIJN1t_tDeuEmsRUsoyG83frY4")
            
        Returns:
            dict with reviews, rating, and other details
        """
        if not self.client:
            logger.error("Google Maps client not initialized")
            return {}
        
        # Check cache first (6 hour cache)
        cache_key = f'google_place_{place_id}'
        cached = cache.get(cache_key)
        
        if cached:
            logger.debug(f"Returning cached Google data for {place_id}")
            return cached
        
        try:
            result = self.client.place(
                place_id=place_id,
                fields=[
                    'name',
                    'rating',
                    'user_ratings_total',
                    'reviews',  # This is what we need!
                    'price_level',
                    'opening_hours',
                    'formatted_address',
                    'geometry',
                    'website',
                    'formatted_phone_number',
                ]
            )
            
            place_data = result.get('result', {})
            
            # Cache for 6 hours (reviews don't change that often)
            cache.set(cache_key, place_data, 60 * 60 * 6)
            
            logger.info(f"Fetched Google data for {place_data.get('name', place_id)}")
            return place_data
            
        except googlemaps.exceptions.ApiError as e:
            logger.error(f"Google API error for {place_id}: {e}")
            return {}
        except Exception as e:
            logger.error(f"Error fetching Google place details for {place_id}: {e}")
            return {}
    
    def get_reviews(self, place_id):
        """
        Get just the reviews for a place
        
        Args:
            place_id: Google Place ID
            
        Returns:
            list of review dicts with:
            - author_name: str
            - rating: int (1-5)
            - text: str
            - time: int (Unix timestamp)
            - relative_time_description: str (e.g., "2 months ago")
        """
        place_data = self.get_place_details(place_id)
        reviews = place_data.get('reviews', [])
        
        logger.info(f"Found {len(reviews)} reviews for place {place_id}")
        return reviews
    
    def get_rating_and_reviews(self, place_id):
        """
        Get both rating and reviews in one call
        
        Returns:
            dict with:
            - rating: float
            - user_ratings_total: int
            - reviews: list
        """
        place_data = self.get_place_details(place_id)
        
        return {
            'rating': place_data.get('rating'),
            'user_ratings_total': place_data.get('user_ratings_total', 0),
            'reviews': place_data.get('reviews', []),
        }
    
    def search_places(self, query, location=None):
        """
        Search for places by name/query
        
        Args:
            query: Search query (e.g., "Dobra Tea Pittsburgh")
            location: Optional tuple of (lat, lng)
            
        Returns:
            list of place results with place_id
        """
        if not self.client:
            logger.error("Google Maps client not initialized")
            return []
        
        try:
            # Use text search
            results = self.client.places(
                query=query,
                location=location,
                radius=5000  # 5km radius
            )
            
            places = results.get('results', [])
            logger.info(f"Found {len(places)} places for query: {query}")
            
            return places
            
        except Exception as e:
            logger.error(f"Error searching places: {e}")
            return []
    
    def find_place_id(self, cafe_name, address=None):
        """
        Find Google Place ID for a cafe
        
        Args:
            cafe_name: Name of the cafe
            address: Optional address to narrow search
            
        Returns:
            str: place_id or None
        """
        query = cafe_name
        if address:
            query += f" {address}"
        
        places = self.search_places(query)
        
        if places:
            # Return the first result's place_id
            return places[0].get('place_id')
        
        logger.warning(f"Could not find place_id for: {query}")
        return None
    
    def search_nearby_cafes(self, latitude, longitude, radius=5000):
        """
        Search for cafes near a location
        
        Args:
            latitude: User's latitude
            longitude: User's longitude
            radius: Search radius in meters (default 5km)
            
        Returns:
            list of cafe dicts with place_id, name, address, rating, etc.
        """
        if not self.client:
            logger.error("Google Maps client not initialized")
            return []
        
        try:
            results = self.client.places_nearby(
                location=(latitude, longitude),
                radius=radius,
                type='cafe'
            )
            
            cafes = results.get('results', [])
            logger.info(f"Found {len(cafes)} cafes near ({latitude}, {longitude})")
            
            # Format the results
            formatted_cafes = []
            for cafe in cafes:
                formatted_cafes.append({
                    'place_id': cafe.get('place_id'),
                    'name': cafe.get('name'),
                    'address': cafe.get('vicinity'),
                    'rating': cafe.get('rating'),
                    'user_ratings_total': cafe.get('user_ratings_total', 0),
                    'price_level': cafe.get('price_level'),
                    'location': cafe.get('geometry', {}).get('location', {}),
                    'is_open': cafe.get('opening_hours', {}).get('open_now'),
                })
            
            return formatted_cafes
            
        except Exception as e:
            logger.error(f"Error searching nearby cafes: {e}")
            return []
    
    def bulk_update_place_ids(self, cafes_queryset):
        """
        Helper to find and set place_ids for multiple cafes
        
        Args:
            cafes_queryset: QuerySet of Cafe objects
            
        Returns:
            dict with update stats
        """
        stats = {'updated': 0, 'failed': 0, 'skipped': 0}
        
        for cafe in cafes_queryset:
            # Skip if already has place_id
            if cafe.google_place_id:
                stats['skipped'] += 1
                continue
            
            # Try to find place_id
            place_id = self.find_place_id(cafe.name, cafe.address)
            
            if place_id:
                cafe.google_place_id = place_id
                cafe.save(update_fields=['google_place_id'])
                stats['updated'] += 1
                logger.info(f"Updated {cafe.name} with place_id: {place_id}")
            else:
                stats['failed'] += 1
                logger.warning(f"Could not find place_id for: {cafe.name}")
        
        return stats
    
    def get_or_create_cafe_from_place_data(self, place_data, cafe_model):
        """
        Get or create a Cafe object from Google Places data
        
        Args:
            place_data: Dict with place_id, name, address, etc.
            cafe_model: The Cafe model class
            
        Returns:
            tuple: (cafe_object, created)
        """
        place_id = place_data.get('place_id')
        
        if not place_id:
            return None, False
        
        # Try to get existing cafe
        try:
            cafe = cafe_model.objects.get(google_place_id=place_id)
            return cafe, False
        except cafe_model.DoesNotExist:
            pass
        
        # Create new cafe
        try:
            location = place_data.get('location', {})
            
            cafe = cafe_model.objects.create(
                name=place_data.get('name'),
                address=place_data.get('address', ''),
                google_place_id=place_id,
                google_rating=place_data.get('rating'),
                price_level=place_data.get('price_level', 2),
                latitude=location.get('lat'),
                longitude=location.get('lng'),
            )
            
            logger.info(f"Created new cafe: {cafe.name}")
            return cafe, True
            
        except Exception as e:
            logger.error(f"Error creating cafe from place data: {e}")
            return None, False

    def get_photo_url(self, photo_reference, max_width=600):
        """
        Get photo URL from Google Places photo reference
        
        Args:
            photo_reference: Photo reference string from Places API
            max_width: Maximum width of the photo (default 600px)
            
        Returns:
            str: Photo URL or None
        """
        if not photo_reference:
            return None
        
        try:
            from django.conf import settings
            api_key = getattr(settings, 'GOOGLE_MAPS_API_KEY', '')
            photo_url = f"https://maps.googleapis.com/maps/api/place/photo?maxwidth={max_width}&photo_reference={photo_reference}&key={api_key}"
            return photo_url
        except Exception as e:
            logger.error(f"Error generating photo URL: {e}")
            return None


    def get_cafe_photos(self, place_id, max_photos=1):
        """
        Get photo URLs for a cafe
        
        Args:
            place_id: Google Place ID
            max_photos: Maximum number of photos to return
            
        Returns:
            list of photo URLs
        """
        if not self.client:
            logger.warning("Google Places client not initialized")
            return []
        
        try:
            # Get place details with photos
            result = self.client.place(
                place_id=place_id,
                fields=['photo']
            )
            
            photos = result.get('result', {}).get('photos', [])
            
            photo_urls = []
            for photo in photos[:max_photos]:
                photo_ref = photo.get('photo_reference')
                if photo_ref:
                    url = self.get_photo_url(photo_ref, max_width=600)
                    if url:
                        photo_urls.append(url)
            
            logger.info(f"Found {len(photo_urls)} photos for place {place_id}")
            return photo_urls
            
        except Exception as e:
            logger.error(f"Error fetching cafe photos for {place_id}: {e}")
            return []