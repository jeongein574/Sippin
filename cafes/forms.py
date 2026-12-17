from django import forms
from django.forms import inlineformset_factory
from .models import Rating, Review, StatusUpdate, Collection, ReviewPhoto
from django.utils import timezone
from datetime import timedelta

class RatingForm(forms.ModelForm):
    """Form for rating a cafe"""
    class Meta:
        model = Rating
        exclude = ['review']
        fields = [
            'overall',
            'coffee_quality',
            'service', 
            'atmosphere',
            'noise_level',
            'study_friendliness',
            'wifi_quality'
        ]
        widgets = {
            'overall': forms.NumberInput(attrs={
                'class': 'rating-input',
                'min': 1,
                'max': 5,
                'step': 1
            }),
            'coffee_quality': forms.NumberInput(attrs={
                'class': 'rating-input',
                'min': 1,
                'max': 5,
                'step': 1
            }),
            'service': forms.NumberInput(attrs={
                'class': 'rating-input',
                'min': 1,
                'max': 5,
                'step': 1
            }),
            'atmosphere': forms.NumberInput(attrs={
                'class': 'rating-input',
                'min': 1,
                'max': 5,
                'step': 1
            }),
            'noise_level': forms.NumberInput(attrs={
                'class': 'rating-input',
                'min': 1,
                'max': 5,
                'step': 1
            }),
            'study_friendliness': forms.NumberInput(attrs={
                'class': 'rating-input',
                'min': 1,
                'max': 5,
                'step': 1
            }),
            'wifi_quality': forms.NumberInput(attrs={
                'class': 'rating-input',
                'min': 1,
                'max': 5,
                'step': 1
            }),
        }
        labels = {
            'overall': 'Overall',
            'coffee_quality': 'Coffee Quality',
            'service': 'Service',
            'atmosphere': 'Atmosphere',
            'noise_level': 'Noise Level (1=Very Quiet, 5=Very Loud)',
            'study_friendliness': 'Study Friendliness',
            'wifi_quality': 'WiFi Quality',
        }


class ReviewForm(forms.ModelForm):
    """Form for writing a review"""
    class Meta:
        model = Review
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-textarea',
                'rows': 4,
                'placeholder': 'Share your experience at this café...',
                'maxlength': 1000
            })
        }
        labels = {
            'text': 'Your Review'
        }

# Allows deleting existing photos on edit
ReviewPhotoFormSet = inlineformset_factory(
    parent_model=Review,
    model=ReviewPhoto,
    fields=('image',),
    extra=0,
    can_delete=True
)

class StatusUpdateForm(forms.ModelForm):
    """Form for updating cafe status"""
    class Meta:
        model = StatusUpdate
        fields = ['status']
        widgets = {
            'status': forms.RadioSelect(attrs={
                'class': 'status-radio'
            })
        }


class CollectionForm(forms.ModelForm):
    """Form for creating/editing collections"""
    class Meta:
        model = Collection
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g., Weekend Favorites'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-textarea',
                'rows': 3,
                'placeholder': 'Describe this collection...'
            })
        }

class InviteForm(forms.Form):
    scheduled_time = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        label='Meeting Time'
    )

    def clean_scheduled_time(self):
        time = self.cleaned_data['scheduled_time']
        now = timezone.now()
        if time < now:
            raise forms.ValidationError("Time cannot be in the past.")
        if time > now + timedelta(hours=2):
            raise forms.ValidationError("Invites can only be within the next 2 hours.")
        return time