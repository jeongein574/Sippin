# Sippin - Product Backlog

## Project Overview
Sippin is a web application that helps users discover cafés best suited to their purpose and vibe preference—whether they're working, chatting, or relaxing with a book. The app combines real-time location data, community-generated reviews, and AI-driven summaries to create a "vibe-based" café discovery experience.

## System Architecture
![System Architecture](docs/images/system-architecture.png)

## User Flow Diagram
![User Flow](docs/images/user-flow-diagram.png)

---

## Complete Feature List

### 1. Authentication & User Management
**Priority: HIGH (Sprint 1)**

- [x] Google OAuth sign-in integration
- [x] User registration via OAuth
- [x] User logout functionality
- [x] Session management
- [x] User profile creation
- [ ] Password reset (future - if not google OAuth)

### 2. Onboarding Quiz
**Priority: HIGH (Sprint 1)**

- [x] First-time user onboarding flow
- [x] Two-question preference quiz:
  - "Are you working, chatting, or reading?"
  - "Do you prefer quiet or busy?"
- [x] Save taste profile to database
- [x] Skip onboarding option
- [x] Redirect to map view after completion

### 3. User Profile Management
**Priority: HIGH (Sprint 1)**

- [x] View user profile page
- [x] Display taste preferences
- [x] Show past reviews and photos
- [x] Display check-in history
- [x] Show saved/favorite cafés
- [x] Edit taste profile at any time
- [x] Profile statistics dashboard
- [ ] Achievement badges (future)

### 4. Map View & Café Discovery
**Priority: HIGH (Sprint 1)**

- [x] Interactive map interface (Google Maps/Leaflet)
- [x] Display cafés near user's geolocation
- [x] Google Places API integration for café data
- [x] Color-coded café markers by vibe index
- [ ] Filter cafés by:
  - [x] Purpose (Work, Chat, Read)
  - [x] Vibe (Quiet, Busy)
  - [ ] Parking availability
  - [ ] "Open Now" status
- [x] Click marker to open café profile
- [ ] Toggle between map view and list view
- [x] Search cafés by name/location

### 5. Café Profile Pages
**Priority: HIGH (Sprint 1)**

- [x] Display café information (name, address, hours)
- [x] Show café photos from Google Places
- [x] Display price range
- [x] Show community ratings breakdown:
  - Taste quality
  - Service
  - Atmosphere/noise level
  - Study-friendliness
- [x] Live check-in count (how many users are there now)
- [ ] Display AI-generated vibe summary
- [ ] Show "Similar cafés" recommendations
- [ ] Amenities list (WiFi, outlets, parking)

### 6. Check-In/Check-Out System
**Priority: HIGH (Sprint 1)**

- [x] Check-in button on café profile
- [x] Record check-in timestamp
- [x] Display live check-in count on map markers
- [x] Display live check-in count on café pages
- [x] Check-out button
- [x] Auto-checkout after 2 hours
- [x] Track visit duration
- [ ] Check-in history page with statistics

### 7. Reviews & Ratings
**Priority: MEDIUM (Sprint 2)**

- [x] Write text reviews for cafés
- [ ] Multi-aspect rating system (1-5 stars):
  - Taste/Coffee quality
  - Service
  - Atmosphere
  - Study-friendliness
- [ ] Upload photos with reviews
- [ ] Edit own reviews
- [ ] Delete own reviews
- [ ] View all reviews for a café
- [ ] Sort reviews by date/rating
- [ ] Like/helpful button on reviews

### 8. AI Features
**Priority: MEDIUM (Sprint 2)**

- [ ] AI-generated vibe summaries for each café
  - Example: "Cozy, quiet, good for studying"
- [ ] Refresh summaries every 8 hours (not real-time)
- [ ] "Similar cafés" recommendations using embeddings
- [ ] Cache AI results to minimize API costs
- [ ] Use Gemini or OpenAI API
- [ ] Display confidence level of recommendations

### 9. Global Community Chat
**Priority: MEDIUM (Sprint 2)**

- [x] Global chat feed interface
- [x] Post messages (e.g., "Heading to La Prima at 2pm—anyone joining?")
- [ ] Real-time updates via WebSockets (Django Channels)
- [ ] Mention cafés in posts (clickable links)
- [ ] Display user profile pictures in chat
- [x] Timestamp for each message
- [ ] Pagination for chat history

### 10. Favorites & Collections
**Priority: MEDIUM (Sprint 2)**

- [x] Save/favorite cafés
- [x] View saved cafés list
- [x] Create custom collections
- [ ] Share collections with other users
- [x] Remove from favorites

### 11. Search & Filters
**Priority: LOW (Sprint 3)**

- [x] Search cafés by name
- [ ] Search by address/neighborhood
- [ ] Advanced filter options:
  - Distance from current location
  - Price range
  - Minimum rating
  - Has parking
  - Open now vs all cafés
- [ ] Save filter preferences

### 12. Notifications (Future Phase)
**Priority: LOW (Future)**

- [ ] Email notifications for replies to reviews
- [ ] Push notifications (if PWA implemented)
- [ ] Notification preferences page
- [ ] Daily digest of popular cafés

### 13. Social Features (Future Phase)
**Priority: LOW (Future)**

- [ ] Friend system
- [ ] Follow other users
- [ ] See friends' check-ins on map
- [ ] Meet-up invites
- [ ] Direct messaging
- [ ] Activity feed

### 14. Analytics & Gamification (Future Phase)
**Priority: LOW (Future)**

- [ ] User leaderboards (most reviews, most check-ins)
- [ ] Achievement system
- [ ] Personalized AI learning from user history
- [ ] "Café explorer" level system
- [ ] Monthly statistics email

### 15. Admin Dashboard (Future Phase)
**Priority: LOW (Future)**

- [ ] Admin-only analytics dashboard
- [ ] Moderate reviews/flag inappropriate content
- [ ] Manually add/edit café information
- [ ] View user statistics
- [ ] API usage monitoring

---

## Technical Requirements

### Performance & Scalability
- Should handle up to 100 concurrent users
- Typical response time under 2 seconds per request
- Use Django cache or Redis for Google API and AI calls

### Security
- HTTPS required for all connections
- Secure Google OAuth flow
- CSRF protection on all forms
- Input validation and sanitization

### External APIs
- **Google OAuth** - User authentication
- **Google Maps/Places API** - Café metadata, hours, photos
- **Gemini/OpenAI API** - AI summaries and recommendations
- **Django Channels** - Real-time chat via WebSockets

### Deployment
- Deploy via AWS EC2
- Media files on AWS S3
- Database: MySQL on AWS RDS
- Static files served via S3

---

## Data Models

### User
- Google OAuth-linked profile with preferences and history
- Fields: `id`, `name`, `email`, `taste_profile`, `joined_at`

### Cafe
- Google Places metadata and computed vibe index
- Fields: `id`, `name`, `location`, `vibe_index`, `rating`, `place_id`

### Review
- User-submitted rating, text, and photo
- Fields: `id`, `user_id`, `cafe_id`, `rating_fields`, `comment`, `photo_url`

### CheckIn
- Tracks active users in cafés
- Fields: `id`, `user_id`, `cafe_id`, `timestamp`, `expiry`

### ChatPost
- Real-time messages in global chat
- Fields: `id`, `user_id`, `message_text`, `timestamp`

### AIRecommendation
- Cached mapping of similar cafés
- Fields: `id`, `cafe_id`, `recommended_cafes_json`, `last_updated`

---

## Out of Scope (Not in MVP)

- Native mobile app
- Email/push notifications
- Friend system or "follow" functionality
- Admin analytics dashboard
- Personalized AI learning from behavior
- Per-café chatrooms (only global chat)
- Payment integration
- Reservation system

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Django templates, JavaScript, Tailwind CSS |
| Backend | Django 4.2+ |
| Database | MySQL |
| AI Integration | Gemini / OpenAI API |
| Maps & Geolocation | Google Maps Platform / Places API |
| Real-time Chat | Django Channels (WebSockets) |
| Deployment | AWS EC2, S3 for static/media files |
| Caching | Django caching framework or Redis |

---

## Success Criteria

1. ✅ Users can sign in with Google OAuth
2. ✅ Users complete onboarding and save preferences
3. ✅ Map displays cafés with accurate locations
4. ✅ Users can check in/out of cafés
5. ✅ Profile pages show user data and check-in history
6. ⏳ Users can write reviews with ratings
7. ⏳ AI generates vibe summaries for cafés
8. ⏳ Global chat allows real-time communication
9. ⏳ Similar café recommendations work accurately
10. ⏳ Site performs well under 100 concurrent users
