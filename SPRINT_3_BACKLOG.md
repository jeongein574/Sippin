# Sippin - Sprint 3 Backlog

**Sprint Duration:** November 5, 2025 - November 11, 2025  
**Sprint Goal:** Fix Google OAuth user interface, invite friends on chat, combine review & ratings, organize style

---

## Sprint Team

| Team Member | Role | Andrew ID |
|-------------|------|-----------|
| Ein | Developer | einj |
| Aditya | Developer | apkulkar |
| Irine | Product Owner | jayyouno |
| Qian | Developer | qiancao |

---

## Sprint 3 Completed Features

### 1. Google OAuth UI/UX Improvement ✅
**Status:** COMPLETE  
**Assigned to:** Qian  

**Tasks Completed:**
- [x] Test both Google OAuth and manual registration flows
- [x] Improve UI for Goggle login/sign up page
- [x] Add forget my password/reset password function
- [x] Connect Google OAuth URL to EC2

**Features Implemented:**
- Users can now reset their password in case they forgot theirs
- Users can now log in / sign up with Google through a more orgainzed UI


**Files Created/Modified:**
- `sippin/settings.py` - Added SOCIALACCOUNT_AUTO_LOGIN, SOCIALACCOUNT_LOGIN_ON_GET, ACCOUNT_EMAIL_VERIFICATION
- ‎`templates/socialaccount/login.html` - Added Google Login UI
- ‎`templates/socialaccount/singup.html` - Added Google Sign Up UI
- `accounts/urls.py` - Deleted OAuth route, Added reset password URLs
- `sippin/urls.py` - Added OAuth route
- `‎templates/accounts/password_reset.html‎` - Created reset password UI
- `‎‎templates/accounts/password_reset_complete.html` - Created reset password UI
- `‎‎templates/accounts/password_reset_confirm.html` - Created reset password UI
- `‎‎templates/accounts/password_reset_done.html` - Created reset password UI
- `‎‎templates/accounts/password_reset_email.html` - Created reset password UI

---

### 2. Reviews & Ratings System ✅
**Status:** COMPLETE  
**Assigned to:** Irine  

**Tasks Completed:**
- [x] Combine review and ratings features into one
- [x] Improve ratings UI on the review tab
- [x] Added 'find this review helpful' feature for each button
- [x] Reflect overall average ratings properly on search tab

**Features Implemented:**
- Users can rate and review at the same page
- Users can vote for reviews if they find them helpful

**Files Created/Modified:**
- `cafes/models.py` - Modified Rating model, Added ReviewHelpful model
- `cafes/views.py` - Added toggle_helpful, Modified add_review, cafe_detail
- `cafes/forms.py` - Modified ReviewForm, RatingForm
- `templates/cafes/add_review.html` - Review creation UI with rating & review combined
- `templates/cafes/cafe_detail.html` - Display reviews and ratings, helpful counts

---

### 3. Profile Page Update ✅
**Status:** COMPLETE  
**Assigned to:** Ein  

**Tasks Completed:**
- [x] Remove Collections page from navigation menu, profile page, urls
- [x] Fixed picture loading issue for similar cafes
- [x] Modify profile page to refelct changes in onboarding quiz
- [x] Modify preferences UI to match that of onboardig quiz 

**Features Implemented:**
- Users can update their preferences for new added attributes


**Files Created/Modified:**
- `templates/cafes/cafe_detail.html` - Fix picture loading issue, 
- `accounts/views.py` - Delete collections tab
- `cafes/urls.py` - Delete urls to collection features
- `templates/accounts/profile.html` - Delete collections display from profile view, Display new preferences from onboarding quiz
- `templates/base.html` - Delete style attributes for Collections
- `templates/accounts//edit_preferences.html` - Add new preferences to be edited

---

### 4. Style Consistency Update  ✅
**Status:** COMPLETE  
**Assigned to:** Ein  

**Tasks Completed:**
- [x] Update html files to make the style of all pages consistent

**Files Created/Modified:**
- `templates/base.html` - Update base html file to keep the style (mainly fonts) the same throught the app

---
### 5. Send Invitation through Global Chat ✅
**Status:** COMPLETE  
**Assigned to:** Aditya  

**Tasks Completed:**
- [x] Implement Send Invitation feature
- [x] Broadcast invitations to global chat

**Features Implemented:**
- Users can now send invitations to global chat
- Users can see invitations to cafes and send chats about it

**Files Created/Modified:**
- `templates/cafes/invite_cafe.html` - Creted UI for inviting friends
- `cafes/forms.py` - Created InviteForm form
- `cafes/models.py` - Created CafeInvite model
- `cafes/views.py` - Added CafeInviteView class (get_success_url, get_context_data, form_valid)
- `templates/cafes/cafe_detail.html` - Added invite friend button
- `chat/consumers.py` - Added logger.warning(f"CHAT MESSAGE EVENT: {event}")
- `templates/chat/room.html` - Added render invitation UI on chat tab


### 6. EC2 Deployment ✅
**Status:** COMPLETE  
**Assigned to:** Aditya  

**Tasks Completed:**
- [x] Enable Websockets
- [x] Deploy website through EC2 instance
- [x] Subdomain setup

**Features Implemented:**
- Users can now send invitations to global chat
- Users can see invitations to cafes and send chats about it

**Files Created/Modified:**
- `sippin/settings.py` - Added EC2 instances to ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS, Elastic IP and subdomain address

  
---

## Sprint 3 Backlog Items NOT Completed
None

---

## Action Items for Final Demo 📋
1. Test geolocation on different browsers and devices
2. Test Redis channel layer in production environment
3. Test global chat with multiple users at the same time

---

## Technical Debt

### Current Technical Debt:
- ⚠️ No tests for WebSocket consumer
- ⚠️ No tests for AI recommendation logic

### From Sprint 2 (Resolved):
- ✅ Combined Review and Ratings
- ✅ Updated Profile Page, Update Preference based on new onboarding quiz
- ✅ Improved Google OAuth UI
- ✅ Delete Collections feature

### New in Sprint 3:
- ✅ Send Invitations through Global Chat
- ✅ Vote for helpful reviews
- ✅ Cloud deployment and domain name
