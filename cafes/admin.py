from django.contrib import admin
from .models import (
    Cafe, CafePhoto, Rating, StatusUpdate, 
    Review, FavoriteCafe, Collection, CheckIn
)

@admin.register(Cafe)
class CafeAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'google_rating', 'price_level', 'created_at']
    list_filter = ['price_level', 'created_at']
    search_fields = ['name', 'address', 'google_place_id']
    readonly_fields = ['google_place_id', 'created_at', 'last_updated']

@admin.register(CafePhoto)
class CafePhotoAdmin(admin.ModelAdmin):
    list_display = ['cafe', 'uploaded_by', 'created_at']
    list_filter = ['created_at']
    search_fields = ['cafe__name', 'caption']

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['user', 'cafe', 'coffee_quality', 'study_friendliness', 'created_at']
    list_filter = ['created_at', 'coffee_quality', 'study_friendliness']
    search_fields = ['user__email', 'cafe__name']

@admin.register(StatusUpdate)
class StatusUpdateAdmin(admin.ModelAdmin):
    list_display = ['cafe', 'user', 'status', 'timestamp']
    list_filter = ['status', 'timestamp']
    search_fields = ['cafe__name', 'user__email']

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'cafe', 'created_at', 'helpful_count']
    list_filter = ['created_at']
    search_fields = ['user__email', 'cafe__name', 'text']

@admin.register(FavoriteCafe)
class FavoriteCafeAdmin(admin.ModelAdmin):
    list_display = ['user', 'cafe', 'added_at']
    list_filter = ['added_at']
    search_fields = ['user__email', 'cafe__name']

@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'user__email']
    filter_horizontal = ['cafes']

@admin.register(CheckIn)
class CheckInAdmin(admin.ModelAdmin):
    list_display = ['user', 'cafe', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['user__email', 'cafe__name']