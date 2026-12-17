from django.urls import path
from . import views

app_name = 'cafes'

urlpatterns = [
    # Main pages
    path('', views.home, name='home'),
    path('map/', views.map_view, name='map'),
    path('search/', views.search, name='search'),
    
    # Cafe details
    path('cafe/<int:cafe_id>/', views.cafe_detail, name='cafe_detail'),
    path('cafe/<int:cafe_id>/rate/', views.rate_cafe, name='rate_cafe'),
    path('<int:cafe_id>/review/add/', views.add_review, name='add_review'),
    path('<int:cafe_id>/review/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('<int:cafe_id>/review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    path('<int:cafe_id>/review/<int:review_id>/helpful/', views.toggle_helpful, name='toggle_helpful'),
    path('cafe/<int:cafe_id>/status/', views.update_status, name='update_status'),
    path('cafe/<int:cafe_id>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('cafe/<int:cafe_id>/upload-photo/', views.upload_photo, name='upload_photo'),

    # API endpoints for AJAX
    path('api/nearby-cafes/', views.api_nearby_cafes, name='api_nearby_cafes'),
    path('api/recommendations/', views.api_recommendations, name='api_recommendations'),

    # Check-in / out
    path('cafe/<int:cafe_id>/checkin/', views.checkin_cafe, name='checkin_cafe'),
    path('cafe/<int:cafe_id>/checkout/', views.checkout_cafe, name='checkout_cafe'),  

    path('api/discover/', views.discover_nearby_cafes, name='discover_nearby'),

    path('<int:pk>/invite/', views.CafeInviteView.as_view(), name='invite_cafe'),
    path('invite/<int:invite_id>/rsvp/', views.rsvp_invite, name='rsvp_invite'),
]