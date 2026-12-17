# Sippin - Sprint 2 Backlog

**Sprint Duration:** October 28, 2025 - November 4, 2025  
**Sprint Goal:** Fix Google OAuth user experience, enhance profile functionality, and improve onboarding flow

---

## Sprint Team

| Team Member | Role | Andrew ID |
|-------------|------|-----------|
| Ein | Developer | einj |
| Aditya | Developer | apkulkar |
| Irine | Developer | jayyouno |
| Qian | Product Owner  | qiancao |

---

## Sprint 2 Completed Features

### 1. Google OAuth Configuration & Manual Registration ✅
**Status:** COMPLETE  
**Assigned to:** Qian  

**Tasks Completed:**
- [x] Configure Django-allauth for Google OAuth
- [x] Set `ACCOUNT_EMAIL_VERIFICATION = 'none'` in settings
- [x] Enable auto-signup for social accounts (`SOCIALACCOUNT_AUTO_SIGNUP = True`)
- [x] Add Google OAuth login button to login page
- [x] Create manual registration form (UserRegistrationForm)
- [x] Implement register view with auto-login
- [x] Create registration template
- [x] Redirect new users to onboarding after registration
- [x] Test both Google OAuth and manual registration flows

**Features Implemented:**
- Users can now sign up/login via **two methods**:
  1. **Google OAuth** - Click "Continue with Google" button
  2. **Manual Registration** - Create account with email/username/password
- Both registration methods redirect to onboarding quiz
- Email verification is disabled for faster onboarding

**Known Issue:**
⚠️ Google OAuth users are still redirected to Django Allauth's default signup confirmation page (unattractive UI). This will be fixed in Sprint 3 by:
- Creating custom `account/signup.html` template
- Or adding `SOCIALACCOUNT_EMAIL_VERIFICATION = 'none'` configuration
- The functionality works, but UX needs improvement

**Files Created/Modified:**
- `sippin/settings.py` - Added ACCOUNT_EMAIL_VERIFICATION and SOCIALACCOUNT_AUTO_SIGNUP
- `accounts/views.py` - Added register view
- `accounts/forms.py` - Created UserRegistrationForm
- `templates/accounts/register.html` - Manual registration UI
- `templates/account/login.html` - Added Google OAuth button
- `accounts/urls.py` - Added registration route

---

### 2. Automatic UserPreference Creation ✅
**Status:** COMPLETE  
**Assigned to:** Qian  

**Tasks Completed:**
- [x] Create Django signals for auto-creating UserPreference
- [x] Implement `post_save` signal handler
- [x] Register signal in AccountsConfig.ready()
- [x] Fix `DoesNotExist` errors when accessing user preferences
- [x] Ensure all new users have preferences object

**Problem Solved:**
Previously, UserPreference objects were only created during onboarding, causing errors for users who skipped onboarding. Now every user gets a UserPreference automatically upon account creation.

**Files Created/Modified:**
- `accounts/signals.py` - Created signal handler
- `accounts/apps.py` - Registered signals in ready() method
- `accounts/views.py` - Simplified preference checking logic

---

### 3. Enhanced Location Capture in Onboarding ✅
**Status:** COMPLETE  
**Assigned to:** 

**Tasks Completed:**
- [x] Add JavaScript geolocation API integration
- [x] Capture user latitude/longitude during onboarding
- [x] Save location name (e.g., "Pittsburgh, PA")
- [x] Set Pittsburgh as default fallback location
- [x] Handle location permission denials gracefully
- [x] Add location fields to UserPreference model

**Files Modified:**
- `accounts/views.py` - Enhanced onboarding view with location capture
- `templates/accounts/onboarding.html` - Added geolocation JavaScript (assumed)
- `accounts/models.py` - Added latitude, longitude, location_name fields (assumed)

---

### 4. Profile Picture Upload ✅
**Status:** COMPLETE  
**Assigned to:** 

**Tasks Completed:**
- [x] Add profile picture upload in edit preferences
- [x] Handle file uploads via POST
- [x] Add "Set to Default" option to remove profile picture
- [x] Implement separate actions (upload, save, default)
- [x] Display success messages for each action
- [x] Save uploaded pictures to User model

**Files Modified:**
- `accounts/views.py` - Added profile picture handling in edit_preferences
- `templates/accounts/edit_preferences.html` - Added file upload UI (assumed)
- `accounts/models.py` - Added profile_picture field to User model (assumed)

---

### 5. Improved Edit Preferences Flow ✅
**Status:** COMPLETE  
**Assigned to:** 

**Tasks Completed:**
- [x] Support multiple form actions (save, upload, default)
- [x] Update location during preference editing
- [x] Keep existing location if update fails
- [x] Add form validation error messages
- [x] Redirect to profile after saving preferences
- [x] Display success messages for each action type

**Files Modified:**
- `accounts/views.py` - Enhanced edit_preferences view with action handling
- `templates/accounts/edit_preferences.html` - Multiple submit buttons (assumed)

---

### 6. Reviews & Ratings System ✅
**Status:** COMPLETE  
**Assigned to:** Irine  

**Tasks Completed:**
- [x] Create Review model with text field and timestamps
- [x] Create ReviewPhoto model for multiple photo uploads (up to 6 photos)
- [x] Implement multi-dimensional Rating model (coffee, service, atmosphere, noise, study, wifi)
- [x] Create add_review view with photo upload (drag & drop interface)
- [x] Create edit_review view with existing photo management
- [x] Create delete_review view with confirmation page
- [x] Implement photo upload validation (max 6 photos, 10MB each, image types only)
- [x] Add review display on cafe detail page
- [x] Show average ratings with progress bars
- [x] Implement review ownership validation (users can only edit/delete their own)
- [x] Add helpful_count field for future voting feature

**Features Implemented:**
- Users can write detailed text reviews
- Upload up to 6 photos per review with drag-and-drop UI
- Edit existing reviews and add/remove photos
- Delete reviews with confirmation
- Multi-dimensional ratings (1-5 scale) for:
  - Coffee Quality
  - Service
  - Atmosphere
  - Noise Level
  - Study Friendliness
  - WiFi Quality
- Display aggregated average ratings on cafe pages
- Review photos display in cafe detail page photo gallery

**Files Created/Modified:**
- `cafes/models.py` - Added Review, ReviewPhoto, Rating models
- `cafes/views.py` - Added add_review, edit_review, delete_review, rate_cafe views
- `cafes/forms.py` - Created ReviewForm, RatingForm (assumed)
- `templates/cafes/add_review.html` - Review creation UI with photo upload
- `templates/cafes/edit_review.html` - Review editing UI
- `templates/cafes/delete_review_confirm.html` - Delete confirmation
- `templates/cafes/cafe_detail.html` - Display reviews and ratings (assumed)

---

### 7. AI-Powered Recommendations with Gemini ✅
**Status:** COMPLETE  
**Assigned to:** Ein  

**Tasks Completed:**
- [x] Integrate Google Gemini 2.0 Flash API
- [x] Create CafeRecommendationService class
- [x] Implement personalized recommendations based on onboarding preferences
- [x] Generate AI vibe summaries for cafes using reviews
- [x] Find similar cafes using AI matching
- [x] Fetch and analyze Google Places reviews
- [x] Combine Sippin app reviews + Google reviews for better insights
- [x] Implement intelligent fallbacks when ratings are N/A
- [x] Cache recommendations and vibe summaries (2-8 hours)
- [x] Add distance-based sorting for nearby cafes
- [x] Create API endpoint for AJAX recommendations

**AI Features:**
1. **Personalized Recommendations:**
   - Analyzes user's onboarding quiz answers (activity, noise, ambiance, WiFi, seating)
   - Considers both Sippin ratings AND Google/Sippin review text
   - Generates match scores (0-100) with detailed reasoning
   - References specific review insights in recommendations
   - Prioritizes nearby cafes when distance is available

2. **Vibe Summaries:**
   - Generates 2-3 sentence summaries of cafe atmosphere
   - Infers missing ratings from Google review text analysis
   - Looks for keywords: "quiet", "loud", "laptop-friendly", "cozy", etc.
   - Provides confident assessments (no "might" or "hard to know")
   - Shows inferred ratings (e.g., "noise: ~2/5" when inferred from reviews)

3. **Similar Cafes:**
   - AI-powered cafe matching based on vibe index and ratings
   - Finds complementary atmospheres
   - Returns top 3 similar cafes

**Smart Review Analysis:**
- Extracts noise levels from review mentions ("peaceful", "bustling")
- Identifies work-friendliness ("great for laptops", "plenty of outlets")
- Detects ambiance keywords ("cozy", "modern", "industrial")
- Assesses WiFi quality from review text

**Files Created/Modified:**
- `cafes/ai_service.py` - Complete AI recommendation service
- `cafes/views.py` - Integrated AI in home, cafe_detail, api_recommendations
- `cafes/google_places_service.py` - Fetch Google reviews
- `sippin/settings.py` - Added GEMINI_API_KEY configuration
- `templates/cafes/home.html` - Display AI recommendations (assumed)
- `templates/cafes/cafe_detail.html` - Show vibe summary and similar cafes

---

### 8. Real-time Chat with Django Channels ✅
**Status:** COMPLETE  
**Assigned to:** Aditya  

**Tasks Completed:**
- [x] Implement WebSocket consumer (ChatConsumer)
- [x] Create WebSocket routing configuration
- [x] Configure ASGI application with Channels
- [x] Set up channel layers (Redis/InMemory)
- [x] Implement real-time message broadcasting
- [x] Add room-based chat support
- [x] Implement message history on connect
- [x] Add parent message/threading support (parent_id)
- [x] Implement automatic message pruning (6-hour cleanup)
- [x] Add authentication checks for WebSocket connections
- [x] Handle WebSocket errors and disconnections
- [x] Implement async database operations with database_sync_to_async

**Features Implemented:**
1. **WebSocket Consumer (chat/consumers.py):**
   - Full AsyncJsonWebsocketConsumer implementation
   - Authenticated user validation (rejects with 4401 if not authenticated)
   - Room-based chat (dynamic room names via URL)
   - Real-time message broadcasting via channel layers
   - Message threading support (reply to specific messages)
   - Automatic stale message cleanup (older than 6 hours)
   - Send recent chat history on connect
   - Error handling with user-friendly messages

2. **WebSocket Routing (chat/routing.py):**
   - URL pattern: `ws/chat/<room_name>/`
   - Integrated with ASGI application

3. **Message Management:**
   - `chat_message` event for new messages
   - `chat_error` event for error notifications
   - Async database operations for performance
   - Parent message validation (prevents referencing deleted messages)

4. **Infrastructure:**
   - Django Channels with Daphne server
   - Redis channel layer (production) or InMemory (development)
   - Proper ASGI configuration in settings.py

**Files Created/Modified:**
- `chat/consumers.py` - Complete AsyncJsonWebsocketConsumer implementation
- `chat/routing.py` - WebSocket URL routing
- `sippin/asgi.py` - ASGI application with Channels routing
- `sippin/settings.py` - Channels and channel layer configuration
- `chat/models.py` - ChatMessage model with

---

## Sprint 2 Backlog Items NOT Completed

### OAuth Signup Page Styling ⏳
**Status:** IN PROGRESS  
**Assigned to:** [To be assigned in Sprint 3]  

**Current Issue:**
- Google OAuth login works functionally but redirects to default Django Allauth signup confirmation page
- The page is functional but has poor UX/UI
- Need to create custom `templates/account/signup.html` template

**Tasks Remaining:**
- [ ] Create custom signup.html template with Sippin branding
- [ ] Add auto-redirect script for OAuth users (skip confirmation page)
- [ ] Test OAuth flow with new template
- [ ] Or add `SOCIALACCOUNT_EMAIL_VERIFICATION = 'none'` to completely skip

**Reason for deferral:** Prioritized core functionality over UI polish. Will address in Sprint 3.

---

## Action Items for Sprint 3 📋
1. ✅ ~~Implement review and rating system~~ (COMPLETE)
2. ✅ ~~Add AI-powered café recommendations~~ (COMPLETE)
3. ✅ ~~Implement real-time WebSocket chat~~ (COMPLETE)
4. **Fix Google OAuth signup page UX** (create custom template)
5. Add comprehensive unit tests for authentication flows
6. Test geolocation on different browsers and devices
7. Add profile picture resizing/compression
8. Add mobile-responsive improvements
9. **Add tests for review CRUD operations**
10. **Add tests for AI recommendation accuracy**
11. **Implement chat enhancements (mentions, profile pics, pagination)**
12. **Add WebSocket load testing and performance monitoring**
13. **Test Redis channel layer in production environment**

---

## Technical Debt

### Current Technical Debt:
- ⚠️ Google OAuth signup confirmation page uses default Django Allauth template (poor UX)
- ⚠️ No automated tests for authentication flows
- ⚠️ Photo upload validation only server-side (should add client-side)
- ⚠️ No tests for WebSocket consumer
- ⚠️ No tests for AI recommendation logic

### From Sprint 1 (Resolved):
- ✅ Fixed UserPreference DoesNotExist errors
- ✅ Removed email verification requirement
- ✅ Improved onboarding redirect logic
- ✅ Added automatic preference creation for all users

### New in Sprint 2:
- ✅ Implemented comprehensive review system with photo uploads
- ✅ Integrated cutting-edge AI (Gemini 2.0) for recommendations
- ✅ Smart review analysis that infers ratings from text
- ✅ Caching strategy for AI-generated content
- ✅ Photo validation and file size limits
- ✅ Full WebSocket implementation for real-time chat
- ✅ Async database operations for performance
- ✅ Message cleanup to prevent database bloat

---

## Notes

- Django signals are now properly configured for automatic UserPreference creation
- All new users (Google OAuth or manual registration) automatically get preferences
- Location capture defaults to Pittsburgh if user denies geolocation permission
- Profile picture upload supports multiple file formats
- Edit preferences page now supports incremental updates without losing data
- **AI recommendation service uses caching to avoid redundant API calls**
- **Vibe summaries are cached for 8 hours, recommendations for 2 hours**
- **Review photo uploads are validated server-side (max 6, 10MB, image types only)**
- **Google reviews are fetched and analyzed alongside Sippin reviews for better insights**
- **AI confidently infers ratings when Sippin data is N/A but Google reviews exist**
- **WebSocket chat uses Redis in production, InMemory for local development**
- **Chat messages older than 6 hours are automatically pruned on each message send**
- **WebSocket connections require authentication (closes with 4401 if not logged in)**
- **Users can register via Google OAuth OR manual email/password registration**
- ⚠️ **Google OAuth signup page UI needs improvement (Sprint 3 task)**

