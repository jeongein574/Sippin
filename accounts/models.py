from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """Custom user model extending Django's AbstractUser"""
    email = models.EmailField(unique=True)
    bio = models.TextField(max_length=500, blank=True)
    profile_picture = models.ImageField(
        upload_to='profile_pics/', 
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def __str__(self):
        return self.email


class UserPreference(models.Model):
    """User preferences from onboarding quiz"""
    ACTIVITY_CHOICES = [
        ('work', 'Work'),
        ('study', 'Study'),
        ('chat', 'Chat'),
        ('read', 'Read'),
    ]
    
    NOISE_CHOICES = [
        ('quiet', 'Quiet'),
        ('moderate', 'Moderate'),
        ('busy', 'Busy'),
    ]
    
    WIFI_IMPORTANCE_CHOICES = [
        ('low', 'Not Important'),
        ('medium', 'Somewhat Important'),
        ('high', 'Very Important'),
    ]
    
    SEATING_CHOICES = [
        ('individual', 'Individual Tables'),
        ('communal', 'Communal Seating'),
        ('both', 'Both'),
        ('any', 'No Preference'),
    ]
    
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    primary_activity = models.CharField(max_length=20, choices=ACTIVITY_CHOICES, default='work')
    noise_preference = models.CharField(max_length=10, choices=NOISE_CHOICES, default='moderate')
    has_completed_onboarding = models.BooleanField(default=False)
    
        
    # Location fields (for distance calculation)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_name = models.CharField(max_length=255, blank=True, default='')
    
    # Additional preference fields
    ambiance_preference = models.TextField(blank=True, default='', help_text="Freeform text describing ideal ambiance")
    wifi_importance = models.CharField(max_length=20, choices=WIFI_IMPORTANCE_CHOICES, default='medium')
    seating_preference = models.CharField(max_length=50, choices=SEATING_CHOICES, default='any')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    def __str__(self):
        return f"{self.user.email}'s preferences"