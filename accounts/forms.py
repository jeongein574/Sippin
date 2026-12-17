from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, UserPreference


class OnboardingForm(forms.ModelForm):
    """Form for onboarding quiz"""
    
    class Meta:
        model = UserPreference
        fields = [
            'primary_activity',
            'noise_preference',
            'ambiance_preference',
            'wifi_importance',
            'seating_preference',
        ]
        
        widgets = {
            'primary_activity': forms.RadioSelect(attrs={
                'class': 'form-radio'
            }),
            'noise_preference': forms.RadioSelect(attrs={
                'class': 'form-radio'
            }),
            'ambiance_preference': forms.Textarea(attrs={
                'class': 'form-textarea',
                'rows': 3,
                'placeholder': 'e.g., cozy and warm, modern and minimalist, rustic and artsy...'
            }),
            'wifi_importance': forms.RadioSelect(attrs={
                'class': 'form-radio'
            }),
            'seating_preference': forms.RadioSelect(attrs={
                'class': 'form-radio'
            }),
        }
        
        labels = {
            'primary_activity': 'What do you usually do at a café?',
            'noise_preference': 'How do you prefer your environment?',
            'ambiance_preference': 'Describe your ideal cafe vibe (optional)',
            'wifi_importance': 'How important is WiFi?',
            'seating_preference': 'Seating preference?',
        }
        
        help_texts = {
            'ambiance_preference': 'Describe the atmosphere you prefer in your own words',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Make ambiance_preference optional
        self.fields['ambiance_preference'].required = False
        
        # Set default values for new users
        if not self.instance.pk:
            self.fields['primary_activity'].initial = 'work'
            self.fields['noise_preference'].initial = 'moderate'
            self.fields['wifi_importance'].initial = 'medium'
            self.fields['seating_preference'].initial = 'any'


class UserProfileForm(forms.ModelForm):
    """Form for editing user profile"""
    class Meta:
        model = User
        fields = ['username', 'bio', 'profile_picture']
        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-textarea',
                'placeholder': 'Tell us a bit about yourself...'
            }),
            'username': forms.TextInput(attrs={
                'class': 'form-input'
            }),
        }

class UserRegistrationForm(UserCreationForm):
    """Form for user registration"""
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['email', 'username', 'password1', 'password2'] 