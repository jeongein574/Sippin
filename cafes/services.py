"""
Google Places API integration service
"""
import requests
from django.conf import settings
from .models import Cafe, CafePhoto

class GooglePlacesService:
    """Service for interacting with Google Places API"""
    
    BASE_URL = "https://maps.googleapis.com/maps/api/place"
    
    @classmethod
    def search_nearby_cafes(cls, latitude, longitude, radius=5000):
        """
        Search for cafes near a location
        
        Args:
            latitude: float
            longitude: float
            radius: int (meters, max 50000)
        
        Returns:
            list of cafe data dictionaries
        """
        url = f"{cls.BASE_URL}/nearbysearch/json"
        params = {
            'location': f"{latitude},{longitude}",
            'radius': radius,
            'type': 'cafe',
            'key': settings.GOOGLE_PLACES_API_KEY,
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == 'OK':
                return data.get('results', [])
            return []
        except requests.RequestException as e:
            print(f"Error fetching cafes: {e}")
            return []
    
    @classmethod
    def get_place_details(cls, place_id):
        """
        Get detailed information about a place
        
        Args:
            place_id: str (Google Place ID)
        
        Returns:
            dict with place details
        """
        url = f"{cls.BASE_URL}/details/json"
        params = {
            'place_id': place_id,
            'fields': 'name,formatted_address,geometry,formatted_phone_number,website,opening_hours,price_level,rating,user_ratings_total,photos',
            'key': settings.GOOGLE_PLACES_API_KEY,
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == 'OK':
                return data.get('result', {})
            return {}
        except requests.RequestException as e:
            print(f"Error fetching place details: {e}")
            return {}
    
    @classmethod
    def save_cafe_from_google(cls, place_data):
        """
        Save or update a cafe from Google Places data
        
        Args:
            place_data: dict from Google Places API
        
        Returns:
            Cafe object
        """
        place_id = place_data.get('place_id')
        
        # Get or create cafe
        cafe, created = Cafe.objects.get_or_create(
            google_place_id=place_id,
            defaults={
                'name': place_data.get('name', ''),
                'address': place_data.get('formatted_address', place_data.get('vicinity', '')),
                'latitude': place_data.get('geometry', {}).get('location', {}).get('lat', 0),
                'longitude': place_data.get('geometry', {}).get('location', {}).get('lng', 0),
                'phone_number': place_data.get('formatted_phone_number', ''),
                'website': place_data.get('website', ''),
                'price_level': place_data.get('price_level'),
                'google_rating': place_data.get('rating'),
                'google_review_count': place_data.get('user_ratings_total', 0),
                'hours_json': place_data.get('opening_hours'),
            }
        )
        
        # Update existing cafe if not just created
        if not created:
            cafe.name = place_data.get('name', cafe.name)
            cafe.address = place_data.get('formatted_address', place_data.get('vicinity', cafe.address))
            cafe.phone_number = place_data.get('formatted_phone_number', cafe.phone_number)
            cafe.website = place_data.get('website', cafe.website)
            cafe.price_level = place_data.get('price_level', cafe.price_level)
            cafe.google_rating = place_data.get('rating', cafe.google_rating)
            cafe.google_review_count = place_data.get('user_ratings_total', cafe.google_review_count)
            cafe.hours_json = place_data.get('opening_hours', cafe.hours_json)
            cafe.save()
        
        # Save photos
        photos = place_data.get('photos', [])
        for photo in photos[:3]:  # Save up to 3 photos
            photo_reference = photo.get('photo_reference')
            if photo_reference:
                CafePhoto.objects.get_or_create(
                    cafe=cafe,
                    google_photo_reference=photo_reference
                )
        
        return cafe
    
    @classmethod
    def get_photo_url(cls, photo_reference, max_width=400):
        """
        Get URL for a Google Places photo
        
        Args:
            photo_reference: str
            max_width: int (max 1600)
        
        Returns:
            str URL
        """
        return f"{cls.BASE_URL}/photo?maxwidth={max_width}&photo_reference={photo_reference}&key={settings.GOOGLE_PLACES_API_KEY}"
    
    @classmethod
    def text_search(cls, query, latitude=None, longitude=None):
        """
        Search for cafes by text query
        
        Args:
            query: str (search term)
            latitude: float (optional, for location bias)
            longitude: float (optional, for location bias)
        
        Returns:
            list of place data
        """
        url = f"{cls.BASE_URL}/textsearch/json"
        params = {
            'query': f"{query} cafe",
            'type': 'cafe',
            'key': settings.GOOGLE_PLACES_API_KEY,
        }
        
        if latitude and longitude:
            params['location'] = f"{latitude},{longitude}"
            params['radius'] = 10000  # 10km for text search
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if data.get('status') == 'OK':
                return data.get('results', [])
            return []
        except requests.RequestException as e:
            print(f"Error in text search: {e}")
            return []