from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login, authenticate
from .models import UserPreference
from .forms import OnboardingForm, UserProfileForm, UserRegistrationForm

def landing_page(request):
    """Landing Page for login"""
    if request.user.is_authenticated:
        try:
            preferences = request.user.preferences
            if preferences.has_completed_onboarding:
                return redirect('cafes:home')
            else:
                return redirect('accounts:onboarding')
        except UserPreference.DoesNotExist:
            return redirect('accounts:onboarding')
    return render(request, 'accounts/landing.html')


@login_required
def profile(request):
    """User profile page"""
    try:
        preferences = request.user.preferences
    except UserPreference.DoesNotExist:
        preferences = None
    
    context = {
        'preferences': preferences,
        'favorites': request.user.favorites.all(),
        'reviews_count': request.user.reviews.count(),
        'checkins_count': request.user.checkins.count(),
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def onboarding(request):
    """Onboarding quiz for new users with location capture"""
    # Check if user already completed onboarding
    try:
        preferences = request.user.preferences
        if preferences.has_completed_onboarding:
            return redirect('cafes:home')
    except UserPreference.DoesNotExist:
        preferences = None
    
    if request.method == 'POST':
        form = OnboardingForm(request.POST, instance=preferences)
        if form.is_valid():
            pref = form.save(commit=False)
            pref.user = request.user
            
            # Capture location from JavaScript
            latitude = request.POST.get('latitude')
            longitude = request.POST.get('longitude')
            location_name = request.POST.get('location_name')
            
            if latitude and longitude:
                try:
                    pref.latitude = float(latitude)
                    pref.longitude = float(longitude)
                    pref.location_name = location_name if location_name else 'Pittsburgh, PA'
                except (ValueError, TypeError):
                    # Fallback to Pittsburgh if conversion fails
                    pref.latitude = 40.4406
                    pref.longitude = -79.9959
                    pref.location_name = 'Pittsburgh, PA'
            else:
                # Default to Pittsburgh if no location provided
                pref.latitude = 40.4406
                pref.longitude = -79.9959
                pref.location_name = 'Pittsburgh, PA'
            
            pref.has_completed_onboarding = True
            pref.save()
            
            messages.success(request, 'Welcome to Sippin! Your preferences have been saved.')
            return redirect('cafes:home')
        else:
            print("Form errors:", form.errors)  # Debug
            messages.error(request, 'Please fix the errors below.')
    else:
        form = OnboardingForm(instance=preferences)
    
    print("Form fields:", form.fields)  # Debug
    return render(request, 'accounts/onboarding.html', {'form': form})


@login_required
def edit_preferences(request):
    """Edit user preferences"""
    try:
        preferences = request.user.preferences
    except UserPreference.DoesNotExist:
        return redirect('accounts:onboarding')
    
    if request.method == 'POST':
        form = OnboardingForm(request.POST, instance=preferences)
        action = request.POST.get('action')

        if request.FILES.get('picture'):  # update profile pic
            request.user.profile_picture = request.FILES['picture']
            request.user.save()
            messages.success(request, 'Profile updated.') 

        if form.is_valid():
            pref = form.save(commit=False)
            
            # Update location if provided
            latitude = request.POST.get('latitude')
            longitude = request.POST.get('longitude')
            location_name = request.POST.get('location_name')
            
            if latitude and longitude:
                try:
                    pref.latitude = float(latitude)
                    pref.longitude = float(longitude)
                    pref.location_name = location_name if location_name else pref.location_name
                except (ValueError, TypeError):
                    pass  # Keep existing location if conversion fails
            
            pref.save()
            
            if action == 'upload':  # update profile pic (just refresh page)
                messages.success(request, 'Your profile picture has been uploaded.')

            if action == 'save':  # save every change -- redirect to profile page
                messages.success(request, 'Your preferences have been updated.')
                return redirect('accounts:profile')
            
            if action == 'default':  # delete profile pic
                request.user.profile_picture = ''
                request.user.save()
        else:
            print("Form errors:", form.errors)  # Debug
            messages.error(request, 'Please fix the errors below.')
    else:
        form = OnboardingForm(instance=preferences)
    
    return render(request, 'accounts/edit_preferences.html', {'form': form})


def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect('accounts:onboarding')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})