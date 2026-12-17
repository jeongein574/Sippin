from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from accounts.models import User
from django.conf import settings

class Cafe(models.Model):
    """Cafe model with Google Places data"""
    # Google Places data
    google_place_id = models.CharField(max_length=255, unique=True, null=True, blank=True)
    name = models.CharField(max_length=255)
    address = models.TextField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    price_level = models.IntegerField(null=True, blank=True)  # 1-4 from Google
    vibe_index = models.IntegerField(default=5, help_text="0-10 scale: 0=very quiet, 10=very busy")

    # Cached data
    hours_json = models.JSONField(blank=True, null=True)  # Store opening hours
    google_rating = models.DecimalField(max_digits=2, decimal_places=1, null=True, blank=True)
    google_review_count = models.IntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    @property
    def average_ratings(self):
        """Calculate average ratings across all dimensions"""
        ratings = self.ratings.all()
        if not ratings:
            return None
        
        return {
            'overall': sum(r.overall for r in ratings) / len(ratings),
            'coffee_quality': sum(r.coffee_quality for r in ratings) / len(ratings),
            'service': sum(r.service for r in ratings) / len(ratings),
            'atmosphere': sum(r.atmosphere for r in ratings) / len(ratings),
            'noise_level': sum(r.noise_level for r in ratings) / len(ratings),
            'study_friendliness': sum(r.study_friendliness for r in ratings) / len(ratings),
            'wifi_quality': sum(r.wifi_quality for r in ratings) / len(ratings),
        }
    
    @property
    def current_status(self):
        """Get most recent status update (within 2 hours)"""
        from django.utils import timezone
        from datetime import timedelta
        
        two_hours_ago = timezone.now() - timedelta(hours=2)
        recent_status = self.status_updates.filter(
            timestamp__gte=two_hours_ago
        ).first()
        
        return recent_status
    
    def is_user_checked_in(self, user):
        """Check if a specific user is currently checked in (within last 2 hours)"""
        from django.utils import timezone
        from datetime import timedelta
        
        two_hours_ago = timezone.now() - timedelta(hours=2)
        
        return CheckIn.objects.filter(
            cafe=self,
            user=user,
            timestamp__gte=two_hours_ago
        ).exists()


class CafePhoto(models.Model):
    """Photos for cafes - both from Google and user uploads"""
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name='photos')
    google_photo_reference = models.CharField(max_length=500, blank=True)
    user_uploaded = models.ImageField(upload_to='cafe_photos/', blank=True, null=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    caption = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Photo for {self.cafe.name}"


class StatusUpdate(models.Model):
    """Real-time quiet/busy status updates"""
    STATUS_CHOICES = [
        ('quiet', 'Quiet'),
        ('busy', 'Busy'),
    ]
    
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name='status_updates')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.cafe.name} is {self.status} at {self.timestamp}"


class Review(models.Model):
    """User reviews for cafes"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name='reviews')
    text = models.TextField(max_length=1000)
    helpful_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Review by {self.user.email} for {self.cafe.name}"

class ReviewPhoto(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='review_photos/%Y/%m/%d/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

class Rating(models.Model):
    """Multi-dimensional ratings for cafes"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings')
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name='ratings')

    review = models.OneToOneField(
        Review,
        on_delete=models.CASCADE,
        related_name='rating',
        null=True,
        blank=True
    )
   
    overall = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        null=True,
        blank=True
    )
    coffee_quality = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    service = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    atmosphere = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    noise_level = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="1=Very Quiet, 5=Very Loud"
    )
    study_friendliness = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    wifi_quality = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email}'s rating of {self.cafe.name}"
    
class ReviewHelpful(models.Model):
    review = models.ForeignKey(Review, on_delete=models.CASCADE, related_name='helpful_votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('review', 'user')

class FavoriteCafe(models.Model):
    """User's favorite cafes"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name='favorited_by')
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'cafe']
        ordering = ['-added_at']
    
    def __str__(self):
        return f"{self.user.email} favorites {self.cafe.name}"


class Collection(models.Model):
    """User-created collections of cafes"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='collections')
    name = models.CharField(max_length=100)
    description = models.TextField(max_length=500, blank=True)
    cafes = models.ManyToManyField(Cafe, related_name='in_collections', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email}'s collection: {self.name}"


class CheckIn(models.Model):
    """User check-ins at cafes (stretch feature)"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='checkins')
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name='checkins')
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user.email} checked in at {self.cafe.name}"
    
class CafeInvite(models.Model):
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name='invites')
    host = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_invites')
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='joined_invites', blank=True)
    declined = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='declined_invites', blank=True)
    scheduled_time = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def is_active(self):
        return timezone.now() < self.expires_at

    def as_chat_payload(self):
        return {
            "id": self.id,
            "cafe_name": self.cafe.name,
            "cafe_id": self.cafe.id,
            "host": self.host.username,
            "scheduled_time": self.scheduled_time.isoformat(),
            "expires_at": self.expires_at.isoformat(),
            "declined": [u.username for u in self.declined.all()],
        }
