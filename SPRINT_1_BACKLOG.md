# Sippin - Sprint 1 Backlog

**Sprint Duration:** October 14, 2025 - October 28, 2025  
**Sprint Goal:** Deliver MVP with authentication, onboarding, map view, check-in/check-out, and basic profile functionality

---

## Sprint Team

| Team Member | Role | Andrew ID |
|-------------|------|-----------|
| Ein | Product Owner | einj |
| Aditya | Developer | apkulkar |
| Irine | Developer | jayyouno |
| Qian | Developer | qiancao |

---

## Sprint 1 Completed Features

### 1. Authentication System ✅
**Status:** COMPLETE  
**Assigned to:** Qian  

**Tasks Completed:**
- [x] Set up Django-allauth
- [x] Configure Google OAuth provider
- [x] Create OAuth credentials in Google Cloud Console
- [x] Implement login flow
- [x] Implement logout functionality
- [x] Create landing page with "Sign in with Google" button
- [x] Test OAuth flow end-to-end

**Files Modified:**
- `sippin/settings.py` - OAuth configuration
- `accounts/urls.py` - Authentication routes
- `templates/landing.html` - Landing page

---

### 2. Onboarding Quiz ✅
**Status:** COMPLETE  
**Assigned to:** Qian  

**Tasks Completed:**
- [x] Create UserPreference model
- [x] Design onboarding form (OnboardingForm)
- [x] Create onboarding view
- [x] Design onboarding template with Tailwind CSS
- [x] Implement form validation
- [x] Save preferences to database
- [x] Add "Skip for now" option
- [x] Redirect to map view after completion

**Files Created/Modified:**
- `accounts/models.py` - UserPreference model
- `accounts/forms.py` - OnboardingForm
- `accounts/views.py` - onboarding view
- `templates/accounts/onboarding.html` - Onboarding UI
- `accounts/urls.py` - Added onboarding route

---

### 3. Map View & Café Discovery ✅
**Status:** COMPLETE  
**Assigned to:** Ein  

**Tasks Completed:**
- [x] Integrate Google Maps JavaScript API
- [x] Create Cafe model with location data
- [x] Implement map view page
- [x] Display café markers on map
- [x] Color-code markers by vibe
- [x] Add click handlers to markers
- [x] Implement basic filtering (purpose, vibe)
- [x] Connect to Google Places API for café data
- [x] Handle user geolocation

**Files Created/Modified:**
- `cafes/models.py` - Cafe model
- `cafes/views.py` - map_view function
- `templates/cafes/map.html` - Map interface
- `static/js/map.js` - Map JavaScript logic
- `cafes/urls.py` - Map route

---

### 4. Check-In/Check-Out System ✅
**Status:** COMPLETE  
**Assigned to:** Irine / Ein  

**Tasks Completed:**
- [x] Create CheckIn model
- [x] Implement check-in view
- [x] Implement check-out view
- [x] Add check-in button to café profile
- [x] Add check-out button
- [x] Display live check-in count on map
- [x] Display live check-in count on café page
- [x] Set auto-expire after 2 hours
- [x] Track check-in timestamps
- [x] Fix checkout_cafe URL routing error

**Files Created/Modified:**
- `cafes/models.py` - CheckIn model
- `cafes/views.py` - checkin_cafe, checkout_cafe views
- `templates/cafes/cafe_detail.html` - Check-in UI
- `cafes/urls.py` - Added check-in/check-out routes

---

### 5. User Profile Pages ✅
**Status:** COMPLETE  
**Assigned to:** Irine / Ein  

**Tasks Completed:**
- [x] Create profile view
- [x] Display user information
- [x] Show taste preferences
- [x] Display check-in history
- [x] Show review count
- [x] List favorite cafés
- [x] Add "Edit Preferences" link
- [x] Create edit_preferences view

**Files Created/Modified:**
- `accounts/views.py` - profile, edit_preferences views
- `templates/accounts/profile.html` - Profile UI
- `templates/accounts/edit_preferences.html` - Edit form
- `accounts/urls.py` - Profile routes

---

### 6. Café Profile Pages ✅
**Status:** COMPLETE  
**Assigned to:** Ein 

**Tasks Completed:**
- [x] Create cafe_detail view
- [x] Display café information (name, address, hours)
- [x] Show photos from Google Places
- [x] Display price range
- [x] Show live check-in count
- [x] Add check-in/check-out buttons
- [x] Display navigation link back to map

**Files Created/Modified:**
- `cafes/views.py` - cafe_detail view
- `templates/cafes/cafe_detail.html` - Café profile UI
- `cafes/urls.py` - Café detail route

---

### 7. Database Models & Migrations ✅
**Status:** COMPLETE  
**Assigned to:** Team   

**Tasks Completed:**
- [x] Design all database models
- [x] Create User model extensions
- [x] Create Cafe model
- [x] Create UserPreference model
- [x] Create CheckIn model
- [x] Create Review model structure (for future)
- [x] Create FavoriteCafe model
- [x] Create Collection models
- [x] Run migrations
- [x] Test model relationships

**Files Created/Modified:**
- `accounts/models.py`
- `cafes/models.py`
- `chat/models.py`
- Migration files in each app

---

### 8. Basic Favorites & Collections ✅
**Status:** COMPLETE  
**Assigned to:** Ein 

**Tasks Completed:**
- [x] Create FavoriteCafe model
- [x] Create Collection model
- [x] Add favorite button to café pages
- [x] Display favorites on profile
- [x] Basic collection creation

**Files Created/Modified:**
- `cafes/models.py` - FavoriteCafe, Collection models
- `cafes/views.py` - Favorite/collection views
- `templates/accounts/profile.html` - Display favorites

---

### 9. Global Community Chat ✅
**Status:** COMPLETE  
**Assigned to:** Aditya 

**Tasks Completed:**
- [x] Create ChatPost model
- [x] Create global chat feed interface
- [x] Implement post message functionality
- [x] Add timestamp to each message
- [x] Create chat view
- [x] Design chat UI with Tailwind CSS
- [x] Display user names with messages
- [x] Basic chat message display

**Tasks Deferred to Sprint 2:**
- [ ] Real-time updates via WebSockets (Django Channels)
- [ ] Mention cafés in posts (clickable links)
- [ ] Display user profile pictures in chat
- [ ] Pagination for chat history

**Files Created/Modified:**
- `chat/models.py` - ChatPost model
- `chat/views.py` - Chat views
- `templates/chat/chat.html` - Chat interface
- `chat/urls.py` - Chat routes


---

## Sprint 1 Backlog Items NOT Completed

### 10. Reviews & Ratings ⏳
**Status:** In Progress
**Assigned to:** [To be assigned in Sprint 2]  

**Reason for deferral:** Prioritized core navigation and check-in functionality first. Will be primary focus for Sprint 2.

---

### 11. AI Recommendations ⏳
**Status:** NOT STARTED  
**Assigned to:** [To be assigned in Sprint 2]  

**Reason for deferral:** Requires significant API integration work. Will tackle after reviews are implemented.

---


## Sprint Retrospective


### What Went Well 
- OAuth integration was smoother than expected
- Map view came together nicely with Google Maps API
- Team communication was effective via GitHub PRs
- Check-in/check-out feature implemented successfully
- Onboarding quiz UI looks great with Tailwind CSS
- Global chat implemented successfully (basic version)

### What Could Be Improved 
- Better coordination on who creates shared templates (onboarding template was missing)
- More frequent git pulls to stay synced with main branch
- Earlier testing of the full user flow end-to-end
- Need to set up proper email backend for testing
- Django Channels for real-time chat deferred to Sprint 2

### Action Items for Sprint 2 
1. Set up Django Channels for real-time WebSocket chat updates
2. Implement review and rating system
3. Integrate AI API for vibe summaries
4. Add more comprehensive filtering options
5. Improve mobile responsiveness
6. Set up automated testing
7. Add chat features: café mentions, profile pictures, pagination

---

## Definition of Done

For Sprint 1, a feature is considered "Done" when:
- ✅ Code is written and follows Django best practices
- ✅ Feature is tested manually
- ✅ Code is committed to feature branch
- ✅ Pull request is created and reviewed
- ✅ PR is merged to main branch
- ✅ Feature works in production environment
- ✅ Documentation is updated (if needed)

---

## Next Sprint (Sprint 2)

**Sprint 2 Goals:**
1. Implement review and rating system
2. Add real-time WebSocket updates to chat (Django Channels)
3. Integrate AI-powered café recommendations
4. Enhance chat features (café mentions, profile pictures, pagination)
5. Improve mobile UI/UX
6. Add comprehensive search and filtering

**Estimated Start Date:** October 28, 2025  
**Estimated End Date:** November 3, 2025

Product owner for Sprint 2: 
