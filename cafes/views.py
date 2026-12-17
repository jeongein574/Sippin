from django.shortcuts import render, redirect, get_object_or_404
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Avg
from django.db import transaction
from django.conf import settings
from django.utils import timezone
from django.urls import reverse
from datetime import timedelta
from math import radians, cos, sin, asin, sqrt
from .models import Cafe, Rating, Review, StatusUpdate, FavoriteCafe, Collection, CafePhoto, CheckIn, ReviewPhoto, CafeInvite, ReviewHelpful
from .forms import RatingForm, ReviewForm, StatusUpdateForm, CollectionForm, ReviewPhotoFormSet, InviteForm
from .services import GooglePlacesService
from .ai_service import recommendation_service
import json
import logging
from .google_places_service import GooglePlacesService
from django.views.generic import FormView
from django.urls import reverse_lazy
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from chat.models import ChatMessage
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.contrib.auth.mixins import LoginRequiredMixin
from decimal import Decimal
from django.db.models import Avg

logger = logging.getLogger(__name__)

MAX_FILES = 6
MAX_SIZE_MB = 10
ALLOWED_PREFIX = 'image/'  # accept any image/* mime


def haversine_distance(lon1, lat1, lon2, lat2):
    """
    Calculate the great circle distance between two points 
    on the earth (specified in decimal degrees)
    Returns distance in miles
    """
    # Convert decimal degrees to radians
    lon1, lat1, lon2, lat2 = map(radians, [float(lon1), float(lat1), float(lon2), float(lat2)])
    
    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    
    # Radius of earth in miles
    miles = 3956 * c
    return round(miles, 1)


def home(request):
    """Landing page with featured cafes and AI recommendations"""
    # Check if user needs onboarding
    if request.user.is_authenticated:
        try:
            if not request.user.preferences.has_completed_onboarding:
                return redirect('accounts:onboarding')
        except:
            return redirect('accounts:onboarding')
    
    # Get user location if authenticated
    user_lat = None
    user_lon = None
    if request.user.is_authenticated:
        try:
            prefs = request.user.preferences
            user_lat = prefs.latitude
            user_lon = prefs.longitude
            
            if not user_lat or not user_lon:
                logger.warning(f"User {request.user.id} has no location set")
        except Exception as e:
            logger.warning(f"Could not get user location: {e}")
    
    # Get recently added cafes
    recent_cafes = Cafe.objects.all().order_by('-created_at')[:12]

    # Add photo URLs and distance to each cafe (FOR EVERYONE - authenticated or not)
    google_places_service = GooglePlacesService()
    for cafe in recent_cafes:
        # Add photos with error handling
        cafe.photo_url = None  # Default to None
        if cafe.google_place_id:
            try:
                photos = google_places_service.get_cafe_photos(cafe.google_place_id, max_photos=1)
                cafe.photo_url = photos[0] if photos else None
                if cafe.photo_url:
                    logger.info(f"Fetched photo for {cafe.name}: {cafe.photo_url}")
                else:
                    logger.warning(f"No photos returned for {cafe.name}")
            except Exception as e:
                logger.error(f"Error fetching photos for {cafe.name}: {e}")
                cafe.photo_url = None
        else:
            logger.warning(f"No google_place_id for {cafe.name}")
        
        # Calculate distance if we have user location
        if user_lat and user_lon and cafe.latitude and cafe.longitude:
            cafe.distance = haversine_distance(user_lon, user_lat, cafe.longitude, cafe.latitude)
        else:
            cafe.distance = None
    
    # Sort by distance if available
    if user_lat and user_lon:
        recent_cafes_with_distance = [c for c in recent_cafes if c.distance is not None]
        recent_cafes_without_distance = [c for c in recent_cafes if c.distance is None]
        recent_cafes = sorted(recent_cafes_with_distance, key=lambda x: x.distance) + recent_cafes_without_distance
    
    # Get recommendations if user is authenticated and has location
    ai_recommendations = []
    if request.user.is_authenticated and user_lat and user_lon:
        try:
            logger.info(f"Fetching AI recommendations for user {request.user.id}")
            
            # Get nearby cafes (within reasonable distance for better recommendations)
            all_cafes = Cafe.objects.filter(
                latitude__isnull=False,
                longitude__isnull=False
            )
            
            # Add distance to all cafes
            cafes_with_distance = []
            for cafe in all_cafes:
                cafe.distance = haversine_distance(user_lon, user_lat, cafe.longitude, cafe.latitude)
                if cafe.distance <= 20:  # Only consider cafes within 20 miles
                    cafes_with_distance.append(cafe)
            
            # Sort by distance
            cafes_with_distance.sort(key=lambda x: x.distance)
            
            logger.info(f"Found {len(cafes_with_distance)} cafes within 20 miles")
            
            if len(cafes_with_distance) > 0:
                # Get AI recommendations
                result = recommendation_service.get_recommendations(
                    user=request.user,
                    cafes_queryset=cafes_with_distance[:30],  # Consider closest 30 cafes
                    limit=6
                )
                
                logger.info(f"AI returned {len(result.get('recommendations', []))} recommendations")
                
                # Add photos and distance to recommended cafes
                for rec in result.get('recommendations', []):
                    cafe_data = rec.get('cafe')
                    if cafe_data:
                        try:
                            cafe_obj = Cafe.objects.get(id=cafe_data['id'])
                            
                            # Fetch photo with error handling
                            cafe_obj.photo_url = None
                            if cafe_obj.google_place_id:
                                try:
                                    photos = google_places_service.get_cafe_photos(
                                        cafe_obj.google_place_id, 
                                        max_photos=1
                                    )
                                    cafe_obj.photo_url = photos[0] if photos else None
                                except Exception as e:
                                    logger.error(f"Error fetching photo for recommended cafe {cafe_obj.name}: {e}")
                                    cafe_obj.photo_url = None
                            
                            # Add distance
                            if user_lat and user_lon and cafe_obj.latitude and cafe_obj.longitude:
                                cafe_obj.distance = haversine_distance(
                                    user_lon, user_lat, 
                                    cafe_obj.longitude, cafe_obj.latitude
                                )
                            else:
                                cafe_obj.distance = 0
                            
                            ai_recommendations.append({
                                'cafe': cafe_obj,
                                'reason': rec.get('reason', ''),
                                'match_score': rec.get('match_score'),
                                'distance': cafe_obj.distance
                            })
                        except Cafe.DoesNotExist:
                            logger.warning(f"Cafe {cafe_data['id']} not found")
                            continue
                
                # Sort recommendations by match score
                ai_recommendations.sort(key=lambda x: x.get('match_score', 0), reverse=True)
                logger.info(f"Successfully prepared {len(ai_recommendations)} recommendations for display")
            else:
                logger.warning(f"No cafes found within 20 miles of user location")
            
        except Exception as e:
            logger.error(f"Error getting recommendations: {e}", exc_info=True)
    elif request.user.is_authenticated and (not user_lat or not user_lon):
        logger.info(f"User {request.user.id} is authenticated but has no location - skipping recommendations")
    
    context = {
        'recent_cafes': recent_cafes,
        'ai_recommendations': ai_recommendations,
        'user_has_location': bool(user_lat and user_lon),
    }
    
    return render(request, 'cafes/home.html', context)

def map_view(request):
    """Interactive map view of cafes"""
    # Get filter parameters
    purpose = request.GET.get('purpose', '')
    status = request.GET.get('status', '')
    
    cafes = Cafe.objects.all()
    
    # Apply filters
    if purpose:
        # Filter based on ratings for specific purposes
        if purpose == 'work' or purpose == 'study':
            cafes = cafes.filter(ratings__study_friendliness__gte=3).distinct()
    
    # Prepare cafe data for map markers
    cafes_data = []
    for cafe in cafes:
        cafe_status = cafe.current_status
        cafes_data.append({
            'id': cafe.id,
            'name': cafe.name,
            'latitude': float(cafe.latitude),
            'longitude': float(cafe.longitude),
            'address': cafe.address,
            'current_status': cafe_status.status if cafe_status else None,
            'rating': float(cafe.google_rating) if cafe.google_rating else None,
        })

    context = {
        'cafes_json': json.dumps(cafes_data),
        'google_maps_api_key': settings.GOOGLE_MAPS_API_KEY,
        'purpose': purpose,
        'status': status,
    }
    return render(request, 'cafes/map.html', context)

def search(request):
    """Search and filter cafes"""
    query = request.GET.get('q', '')
    purpose = request.GET.get('purpose', '')
    status_filter = request.GET.get('status', '')
    price = request.GET.get('price', '')
    
    cafes = Cafe.objects.all()
    
    # Text search
    if query:
        cafes = cafes.filter(
            Q(name__icontains=query) | 
            Q(address__icontains=query)
        )
    
    # Purpose filter
    if purpose in ['work', 'study']:
        cafes = cafes.filter(ratings__study_friendliness__gte=3).distinct()
    elif purpose == 'chat':
        cafes = cafes.filter(ratings__atmosphere__gte=4).distinct()
    
    # Price filter
    if price:
        cafes = cafes.filter(price_level=int(price))
    
    # Status filter
    if status_filter:
        two_hours_ago = timezone.now() - timedelta(hours=2)
        
        cafe_ids = StatusUpdate.objects.filter(
            status=status_filter,
            timestamp__gte=two_hours_ago
        ).values_list('cafe_id', flat=True)
        
        cafes = cafes.filter(id__in=cafe_ids)

    # Annotate with average ratings
    cafes = cafes.annotate(
        avg_rating=Avg('ratings__coffee_quality')
    ).order_by('-avg_rating')
    
    # Convert to list for adding attributes
    cafes_list = list(cafes)
    
    # Initialize Google Places service
    google_places_service = GooglePlacesService()
    
    # Add distance if user is authenticated
    if request.user.is_authenticated:
        try:
            user_lat = request.user.preferences.latitude
            user_lon = request.user.preferences.longitude
            
            for cafe in cafes_list:
                if cafe.latitude and cafe.longitude:
                    cafe.distance = haversine_distance(user_lon, user_lat, cafe.longitude, cafe.latitude)
                else:
                    cafe.distance = None
        except:
            pass
    
    # Add photo_url to each cafe 
    for cafe in cafes_list:
        if cafe.google_place_id:
            photos = google_places_service.get_cafe_photos(cafe.google_place_id, max_photos=1)
            cafe.photo_url = photos[0] if photos else None
        else:
            cafe.photo_url = None

    
    context = {
        'cafes': cafes_list,
        'query': query,
        'purpose': purpose,
        'status_filter': status_filter,
        'price': price,
    }
    return render(request, 'cafes/search.html', context)

def cafe_detail(request, cafe_id):
    """Detailed view of a single cafe with AI vibe summary"""
    google_places_service = GooglePlacesService()
    cafe = get_object_or_404(Cafe, id=cafe_id)

    # Calculate distance if user is authenticated
    if request.user.is_authenticated:
        try:
            user_lat = request.user.preferences.latitude
            user_lon = request.user.preferences.longitude
            if cafe.latitude and cafe.longitude:
                cafe.distance = haversine_distance(user_lon, user_lat, cafe.longitude, cafe.latitude)
        except:
            cafe.distance = None

    # Auto-cleanup: Delete check-ins older than 2 hours
    two_hours_ago = timezone.now() - timedelta(hours=2)
    CheckIn.objects.filter(timestamp__lt=two_hours_ago).delete()
    
    # Get ratings and reviews
    ratings = cafe.ratings.all()
    reviews = cafe.reviews.all()[:10]
    
    # Check if user has rated this cafe
    user_rating = None
    user_favorite = False
    user_helpful_ids = set()
    if request.user.is_authenticated:
        try:
            user_rating = (
                Rating.objects
                .filter(user=request.user, cafe=cafe)
                .order_by('-updated_at', '-created_at', '-id')
                .first()
)
        except Rating.DoesNotExist:
            pass
        user_helpful_ids = set(
                                ReviewHelpful.objects
                                .filter(user=request.user, review__cafe=cafe)
                                .values_list('review_id', flat=True)
                            )
        user_favorite = FavoriteCafe.objects.filter(
            user=request.user, 
            cafe=cafe
        ).exists()
        
    # Calculate average ratings
    avg_ratings = cafe.average_ratings
    
    # Convert ratings to percentages for progress bars
    ratings_percentages = {}
    if avg_ratings:
        for key, value in avg_ratings.items():
            if value:
                ratings_percentages[key] = int((value / 5.0) * 100)
            else:
                ratings_percentages[key] = 0


    # Get current status
    current_status = cafe.current_status
    
    # Get photos - FETCH GOOGLE PHOTO URLS
    photos = []

    # Display review photos if they exist (Priotizing these over Google photos)
    review_photos = [p for r in reviews for p in r.photos.all()]
    for photo in review_photos:
        photos.append({
            'url': photo.image.url,
            'is_google': False,
            'is_review': True,
        })

    if cafe.google_place_id:
        try:
            # Fetch Google photo URLs (up to 6 photos)
            photo_urls = google_places_service.get_cafe_photos(cafe.google_place_id, max_photos=6)
            for url in photo_urls:
                photos.append({
                    'url': url,
                    'is_google': True
                })
        except Exception as e:
            logger.error(f"Error fetching Google photos: {e}")

    # Add user-uploaded photos
    user_photos = cafe.photos.filter(user_uploaded__isnull=False)[:6]
    for photo in user_photos:
        photos.append({
            'url': photo.user_uploaded.url,
            'is_google': False,
            'caption': photo.caption
        })

    # Check if user is currently checked in
    user_checked_in = False
    if request.user.is_authenticated:
        user_checked_in = cafe.is_user_checked_in(request.user)

    # Fetch Google reviews for this cafe
    google_reviews = []
    if cafe.google_place_id:
        try:
            google_reviews = google_places_service.get_reviews(cafe.google_place_id)
            logger.info(f"Fetched {len(google_reviews)} Google reviews for cafe {cafe.id}")
        except Exception as e:
            logger.error(f"Could not fetch Google reviews for cafe {cafe.id}: {e}")
    
    # Get AI vibe summary with both app reviews and Google reviews
    vibe_summary = None
    try:
        vibe_summary = recommendation_service.get_cafe_vibe_summary(
            cafe=cafe,
            reviews=reviews,
            google_reviews=google_reviews
        )
        logger.info(f"Generated vibe summary for cafe {cafe.id}")
    except Exception as e:
        logger.error(f"Failed to generate vibe summary: {e}")
        # Fallback to simple description
        vibe_summary = f"A cafe in {cafe.address.split(',')[0] if cafe.address else 'Pittsburgh'}"
    
    # Get similar cafes using AI
    similar_cafes = []
    try:
        similar_cafes = recommendation_service.get_similar_cafes(
            cafe=cafe,
            all_cafes=Cafe.objects.all(),
            limit=3
        )
        
        for similar_cafe in similar_cafes:
            # Add distance to similar cafes
            if request.user.is_authenticated:
                try:
                    user_lat = request.user.preferences.latitude
                    user_lon = request.user.preferences.longitude
                    if similar_cafe.latitude and similar_cafe.longitude:
                        similar_cafe.distance = haversine_distance(
                            user_lon, user_lat, 
                            similar_cafe.longitude, similar_cafe.latitude
                        )
                except:
                    pass

            # Fetch photo for this cafe
            if similar_cafe.google_place_id:
                try:
                    photo_urls = google_places_service.get_cafe_photos(similar_cafe.google_place_id, max_photos=1)
                    similar_cafe.photo_url = photo_urls[0] if photo_urls else None
                except:
                    similar_cafe.photo_url = None
            else:
                similar_cafe.photo_url = None

        
        logger.info(f"Found {len(similar_cafes)} similar cafes for cafe {cafe.id}")

    except Exception as e:
        logger.error(f"Failed to get similar cafes: {e}")
        # Get cafes with similar ratings
        if cafe.google_rating:
            similar_cafes = Cafe.objects.exclude(id=cafe.id).filter(
                google_rating__gte=cafe.google_rating - 0.5,
                google_rating__lte=cafe.google_rating + 0.5
            )[:3]

    context = {
        'cafe': cafe,
        'ratings': ratings,
        'reviews': reviews,
        'avg_ratings': avg_ratings,
        'ratings_percentages': ratings_percentages,
        'current_status': current_status,
        'user_rating': user_rating,
        'user_favorite': user_favorite,
        'user_checked_in': user_checked_in,
        'photos': photos,
        'vibe_summary': vibe_summary,
        'similar_cafes': similar_cafes,
        'google_maps_api_key': settings.GOOGLE_MAPS_API_KEY,
        'user_helpful_ids': user_helpful_ids,

    }
    return render(request, 'cafes/cafe_detail.html', context)

@login_required
def rate_cafe(request, cafe_id):
    """Rate a cafe"""
    cafe = get_object_or_404(Cafe, id=cafe_id)
    
    # Get or create existing rating
    try:
        rating = Rating.objects.get(user=request.user, cafe=cafe)
    except Rating.DoesNotExist:
        rating = None
    
    if request.method == 'POST':
        form = RatingForm(request.POST, instance=rating)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.user = request.user
            rating.cafe = cafe
            rating.save()
            messages.success(request, 'Your rating has been saved!')
            return redirect('cafes:cafe_detail', cafe_id=cafe.id)
    else:
        form = RatingForm(instance=rating)
    
    context = {
        'form': form,
        'cafe': cafe,
        'rating': rating,
    }
    return render(request, 'cafes/rate_cafe.html', context)


@login_required
def add_review(request, cafe_id):
    """Add a review for a cafe"""
    cafe = get_object_or_404(Cafe, id=cafe_id)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        rating_form = RatingForm(request.POST)
        files = request.FILES.getlist('photos')

        # Server-side validation for files
        errors = []
        if len(files) > MAX_FILES:
            errors.append(f'Please upload at most {MAX_FILES} photos.')

        valid_files = []
        for f in files:
            if not f.content_type.startswith(ALLOWED_PREFIX):
                errors.append(f'"{f.name}" is not an image.')
                continue
            if f.size > MAX_SIZE_MB * 1024 * 1024:
                errors.append(f'"{f.name}" exceeds {MAX_SIZE_MB} MB.')
                continue
            valid_files.append(f)

        if errors:
            for e in errors:
                messages.error(request, e)

        if form.is_valid() and rating_form.is_valid() and not errors:
            with transaction.atomic(): # all or nothing
                review = form.save(commit=False)
                review.user = request.user
                review.cafe = cafe
                review.save()

                rating = rating_form.save(commit=False)
                rating.user = request.user
                rating.cafe = cafe
                rating.review = review
                rating.save()

                for f in valid_files:
                    ReviewPhoto.objects.create(review=review, image=f)

            messages.success(request, 'Your review has been posted!')
            return redirect('cafes:cafe_detail', cafe_id=cafe.id)
        else:
            if form.errors:
                messages.error(request, f"Review error: {form.errors.as_text()}")
            if rating_form.errors:
                messages.error(request, f"Rating error: {rating_form.errors.as_text()}")

    else:
        form = ReviewForm()
        rating_form = RatingForm()
    
    context = {
        'review': form,
        'rating': rating_form,
        'cafe': cafe,
    }
    return render(request, 'cafes/add_review.html', context)

def _owner_or_403(request, review):
    if review.user_id != request.user.id:
        raise PermissionDenied("You cannot modify someone else's review.")

@login_required
def edit_review(request, cafe_id, review_id):
    """Reuse add_review.html with existing data prefilled."""
    cafe = get_object_or_404(Cafe, id=cafe_id)
    review = get_object_or_404(Review, id=review_id, cafe=cafe, user=request.user)

    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        files = request.FILES.getlist('photos')  # new photos you add during edit
        valid_files, errors = [], []
        # keep it simple: we just append (no deletion here)
        if review.photos.count() + len(files) > MAX_FILES:
            errors.append(f'You can have up to {MAX_FILES} photos total.')

        for f in files:
            if not f.content_type.startswith('image/'):
                errors.append(f'"{f.name}" is not an image.')
            elif f.size > MAX_SIZE_MB * 1024 * 1024:
                errors.append(f'"{f.name}" exceeds {MAX_SIZE_MB} MB.')
            else:
                valid_files.append(f)

        if form.is_valid() and not errors:
            form.save()
            for f in valid_files:
                ReviewPhoto.objects.create(review=review, image=f)
            messages.success(request, 'Your review was updated.')
            return redirect('cafes:cafe_detail', cafe_id=cafe.id)
        for e in errors:
            messages.error(request, e)
    else:
        form = ReviewForm(instance=review)

    return render(request, 'cafes/add_review.html', {
        'cafe': cafe,
        'form': form,
        'editing': True,
        'form_action': reverse('cafes:edit_review', args=[cafe.id, review.id]),
        'existing_photos': review.photos.all(),  # show on the page if you’d like
        'MAX_FILES': MAX_FILES,
        'MAX_SIZE_MB': MAX_SIZE_MB,
    })

@login_required
def delete_review(request, cafe_id, review_id):
    cafe = get_object_or_404(Cafe, id=cafe_id)
    review = get_object_or_404(Review, id=review_id, cafe=cafe)
    _owner_or_403(request, review)

    if request.method == 'POST':
        # Delete cascades to ReviewPhoto via FK on_delete=CASCADE
        review.delete()
        messages.success(request, 'Your review was deleted.')
        return redirect('cafes:cafe_detail', cafe_id=cafe.id)

    return render(request, 'cafes/delete_review_confirm.html', {
        'cafe': cafe,
        'review': review,
    })

@login_required
def toggle_helpful(request, cafe_id, review_id):
    review = get_object_or_404(Review, id=review_id, cafe_id=cafe_id)
    vote, created = ReviewHelpful.objects.get_or_create(review=review, user=request.user)
    if not created:
        vote.delete()
        review.helpful_count = max(0, review.helpful_count - 1)
        review.save(update_fields=['helpful_count'])
    else:
        review.helpful_count += 1
        review.save(update_fields=['helpful_count'])
    return redirect('cafes:cafe_detail', cafe_id=cafe_id)

@login_required
def update_status(request, cafe_id):
    """Update cafe status (quiet/busy)"""
    cafe = get_object_or_404(Cafe, id=cafe_id)
    
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in ['quiet', 'busy']:
            StatusUpdate.objects.create(
                cafe=cafe,
                user=request.user,
                status=status
            )
            messages.success(request, f'Status updated: {cafe.name} is {status}!')
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'status': status})
        
        return redirect('cafes:cafe_detail', cafe_id=cafe.id)
    
    return redirect('cafes:cafe_detail', cafe_id=cafe.id)


@login_required
def toggle_favorite(request, cafe_id):
    """Add or remove cafe from favorites"""
    cafe = get_object_or_404(Cafe, id=cafe_id)
    
    favorite, created = FavoriteCafe.objects.get_or_create(
        user=request.user,
        cafe=cafe
    )
    
    if not created:
        favorite.delete()
        messages.success(request, f'Removed {cafe.name} from favorites.')
        is_favorite = False
    else:
        messages.success(request, f'Added {cafe.name} to favorites!')
        is_favorite = True
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'is_favorite': is_favorite})
    
    return redirect('cafes:cafe_detail', cafe_id=cafe.id)


@login_required
def upload_photo(request, cafe_id):
    """Upload a photo for a cafe"""
    cafe = get_object_or_404(Cafe, id=cafe_id)
    
    if request.method == 'POST':
        photo = request.FILES.get('photo')
        caption = request.POST.get('caption', '')
        
        if photo:
            CafePhoto.objects.create(
                cafe=cafe,
                user_uploaded=photo,
                uploaded_by=request.user,
                caption=caption
            )
            messages.success(request, 'Photo uploaded successfully!')
        
        return redirect('cafes:cafe_detail', cafe_id=cafe.id)
    
    return redirect('cafes:cafe_detail', cafe_id=cafe.id)


@login_required
def collections_list(request):
    """List all user's collections"""
    collections = Collection.objects.filter(user=request.user)
    
    context = {
        'collections': collections,
    }
    return render(request, 'cafes/collections_list.html', context)


@login_required
def create_collection(request):
    """Create a new collection"""
    if request.method == 'POST':
        form = CollectionForm(request.POST)
        if form.is_valid():
            collection = form.save(commit=False)
            collection.user = request.user
            collection.save()
            messages.success(request, 'Collection created!')
            return redirect('cafes:collections_list')
    else:
        form = CollectionForm()
    
    context = {
        'form': form,
    }
    return render(request, 'cafes/create_collection.html', context)


@login_required
def collection_detail(request, collection_id):
    """View a collection"""
    collection = get_object_or_404(Collection, id=collection_id, user=request.user)
    
    context = {
        'collection': collection,
    }
    return render(request, 'cafes/collection_detail.html', context)


@login_required
def add_to_collection(request, collection_id, cafe_id):
    """Add a cafe to a collection"""
    collection = get_object_or_404(Collection, id=collection_id, user=request.user)
    cafe = get_object_or_404(Cafe, id=cafe_id)
    
    collection.cafes.add(cafe)
    messages.success(request, f'Added {cafe.name} to {collection.name}!')
    
    return redirect('cafes:cafe_detail', cafe_id=cafe.id)


# API endpoints for AJAX requests
@login_required
def api_nearby_cafes(request):
    """API endpoint to get nearby cafes"""
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    
    if not lat or not lng:
        return JsonResponse({'error': 'Missing coordinates'}, status=400)
    
    # Search Google Places for nearby cafes
    results = GooglePlacesService.search_nearby_cafes(float(lat), float(lng))
    
    # Save cafes to database
    cafes_data = []
    for place in results[:20]:  # Limit to 20 cafes
        cafe = GooglePlacesService.save_cafe_from_google(place)
        
        # Calculate distance
        distance = haversine_distance(float(lng), float(lat), cafe.longitude, cafe.latitude)
        
        cafes_data.append({
            'id': cafe.id,
            'name': cafe.name,
            'address': cafe.address,
            'latitude': float(cafe.latitude),
            'longitude': float(cafe.longitude),
            'rating': float(cafe.google_rating) if cafe.google_rating else None,
            'distance': distance,
        })
    
    # Sort by distance
    cafes_data.sort(key=lambda x: x['distance'])
    
    return JsonResponse({'cafes': cafes_data})


@login_required
def api_recommendations(request):
    """API endpoint for AI-powered recommendations using Gemini"""
    try:
        # Get user location
        user_lat = request.user.preferences.latitude
        user_lon = request.user.preferences.longitude
        
        # Get nearby cafes
        all_cafes = Cafe.objects.filter(
            latitude__isnull=False,
            longitude__isnull=False
        )
        
        cafes_with_distance = []
        for cafe in all_cafes:
            distance = haversine_distance(user_lon, user_lat, cafe.longitude, cafe.latitude)
            if distance <= 20:  # Only cafes within 20 miles
                cafe.distance = distance
                cafes_with_distance.append(cafe)
        
        # Sort by distance
        cafes_with_distance.sort(key=lambda x: x.distance)
        
        # Get AI recommendations
        rec_data = recommendation_service.get_recommendations(
            user=request.user,
            cafes_queryset=cafes_with_distance[:30],
            limit=10
        )
        
        recommendations = rec_data.get('recommendations', [])
        
        # Format for JSON response
        cafes_data = []
        for rec in recommendations:
            cafe_info = rec.get('cafe', {})
            cafes_data.append({
                'id': cafe_info.get('id'),
                'name': cafe_info.get('name'),
                'address': cafe_info.get('address'),
                'rating': cafe_info.get('rating'),
                'distance': rec.get('distance', 0),
                'match_score': rec.get('match_score'),
                'reason': rec.get('reason', 'Recommended for you'),
            })
        
        return JsonResponse({'recommendations': cafes_data, 'ai_powered': True})
        
    except Exception as e:
        logger.error(f"AI recommendations API failed: {e}")
        return JsonResponse({'recommendations': [], 'ai_powered': False})

    
@login_required
def checkin_cafe(request, cafe_id):
    """
    Check in at a café
    Creates a CheckIn record and shows confirmation page
    """
    cafe = get_object_or_404(Cafe, id=cafe_id)
    
    if request.method == 'POST':
        # Create the check-in
        checkin = CheckIn.objects.create(
            user=request.user,
            cafe=cafe
        )
        
        # Calculate user's check-in stats
        total_checkins = CheckIn.objects.filter(user=request.user).count()
        unique_cafes = CheckIn.objects.filter(user=request.user).values('cafe').distinct().count()
        
        context = {
            'cafe': cafe,
            'checkin': checkin,
            'total_checkins': total_checkins,
            'unique_cafes': unique_cafes,
        }
        return render(request, 'cafes/checkin_confirm.html', context)
    
    # If GET request, redirect back to café detail
    return redirect('cafes:cafe_detail', cafe_id=cafe.id)


@login_required
def checkout_cafe(request, cafe_id):
    """
    Manual checkout from a café
    Deletes the user's most recent check-in at this café
    """
    cafe = get_object_or_404(Cafe, id=cafe_id)
    
    if request.method == 'POST':
        # Find user's most recent check-in at this café
        recent_checkin = CheckIn.objects.filter(
            user=request.user,
            cafe=cafe
        ).order_by('-timestamp').first()
        
        if recent_checkin:
            # Delete the check-in
            recent_checkin.delete()
            messages.success(request, f'Checked out from {cafe.name}')
        else:
            messages.info(request, f'You were not checked in at {cafe.name}')
        
        return redirect('cafes:cafe_detail', cafe_id=cafe.id)
    
    return redirect('cafes:cafe_detail', cafe_id=cafe.id)

def discover_nearby_cafes(request):
    """API endpoint to discover cafes near user's location"""
    google_places_service = GooglePlacesService()

    try:
        latitude = float(request.GET.get('lat'))
        longitude = float(request.GET.get('lng'))
        radius = int(request.GET.get('radius', 5000))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Invalid lat/lng parameters'}, status=400)
    
    logger.info(f"Discovering cafes near ({latitude}, {longitude})")
    
    # Search Google Places for nearby cafes
    places_results = google_places_service.search_nearby_cafes(
        latitude=latitude,
        longitude=longitude,
        radius=radius
    )
    
    logger.info(f"Found {len(places_results)} places from Google")
    
    # Get or create cafes in database
    cafes = []
    for place_data in places_results:
        cafe, created = google_places_service.get_or_create_cafe_from_place_data(
            place_data=place_data,
            cafe_model=Cafe
        )
        
        if cafe:
            # Calculate distance
            distance = haversine_distance(longitude, latitude, cafe.longitude, cafe.latitude)
            
            # Get Google reviews for vibe summary
            google_reviews = google_places_service.get_reviews(cafe.google_place_id)
            
            # Generate AI vibe summary
            vibe_summary = recommendation_service.get_cafe_vibe_summary(
                cafe=cafe,
                reviews=cafe.reviews.all()[:10],
                google_reviews=google_reviews
            )
            
            cafes.append({
                'id': cafe.id,
                'name': cafe.name,
                'address': cafe.address,
                'rating': cafe.google_rating,
                'latitude': cafe.latitude,
                'longitude': cafe.longitude,
                'distance': distance,
                'vibe_summary': vibe_summary,
                'vibe_index': cafe.vibe_index,
                'current_status': 'quiet' if cafe.vibe_index <= 5 else 'busy',
            })
    
    # Sort by distance
    cafes.sort(key=lambda x: x['distance'])
    
    logger.info(f"Returning {len(cafes)} cafes to frontend")
    
    return JsonResponse({
        'cafes': cafes,
        'count': len(cafes),
    })

class CafeInviteView(LoginRequiredMixin, FormView):
    form_class = InviteForm
    template_name = 'cafes/invite_cafe.html'

    def get_success_url(self):
        return reverse_lazy('cafes:cafe_detail', kwargs={'cafe_id': self.kwargs['pk']})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cafe = get_object_or_404(Cafe, id=self.kwargs['pk'])
        context['cafe'] = cafe
        context['now'] = timezone.now()
        context['max_time'] = timezone.now() + timedelta(hours=2)
        return context

    def form_valid(self, form):
        cafe = get_object_or_404(Cafe, id=self.kwargs['pk'])
        now = timezone.now()

        scheduled_time = form.cleaned_data.get('scheduled_time') or now

        if scheduled_time > now + timedelta(hours=2):
            messages.error(self.request, "You can only schedule invites within the next two hours.")
            return self.form_invalid(form)

        # Create invite record
        invite = CafeInvite.objects.create(
            cafe=cafe,
            host=self.request.user,
            scheduled_time=scheduled_time,
            expires_at=scheduled_time + timedelta(hours=2)
        )
        invite.participants.add(self.request.user)

        # Save to chat history
        from chat.models import ChatMessage
        logger.debug("Creating chat message for invite.")
        ChatMessage.objects.create_message(
            user=self.request.user,
            content=f"☕ {self.request.user.username} invited everyone to {cafe.name} "
                    f"at {scheduled_time.strftime('%I:%M %p')}!",
            room_name="lounge",
        )

        # Broadcast live to chat
        channel_layer = get_channel_layer()
        logger.debug("Broadcasting invite to chat_lounge.")
        async_to_sync(channel_layer.group_send)(
            "chat_lounge",
            {
                "type": "chat_message",
                "message": {
                    "invite": invite.as_chat_payload(),
                    "text": f"☕ {self.request.user.username} invited everyone to {cafe.name} "
                            f"at {scheduled_time.strftime('%I:%M %p')}!",
                    "type": "invite"
                },
            },
        )

        messages.success(
            self.request,
            f"Invite sent for {cafe.name} at {scheduled_time.strftime('%I:%M %p')}!"
        )
        return super().form_valid(form)
    
@login_required
def rsvp_invite(request, invite_id):
    action = request.POST.get('action')
    invite = get_object_or_404(CafeInvite, id=invite_id)

    if action == 'join':
        invite.participants.add(request.user)
        invite.declined.remove(request.user)
    elif action == 'decline':
        invite.declined.add(request.user)
        invite.participants.remove(request.user)

    # Broadcast RSVP update
    channel_layer = get_channel_layer()
    print("DEBUG: Broadcasting RSVP update to chat_lounge")
    async_to_sync(channel_layer.group_send)(
        "chat_lounge",  # ✅ correct group name
        {
            "type": "chat_message",
            "message": {
                "invite": invite.as_chat_payload(),
                "text": f"{request.user.username} {'joined' if action == 'join' else 'declined'} the invite to {invite.cafe.name}",
                "type": "rsvp_update"
            },
        },
    )

    return JsonResponse({
        "status": "ok",
        "invite": invite.as_chat_payload()
    })
