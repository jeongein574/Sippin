"""
AI Service for Gemini-powered Cafe Recommendations
Uses Google's Gemini Flash 2.5 model for personalized recommendations based on user preferences
"""

import google.generativeai as genai
from django.conf import settings
from django.core.cache import cache
from django.db.models import Avg
import json
import logging

logger = logging.getLogger(__name__)


class CafeRecommendationService:
    """Service for generating AI-powered cafe recommendations"""
    
    def __init__(self):
        """Initialize Gemini API"""
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    def _get_vibe_index(self, cafe):
        """
        Get or calculate vibe index for a cafe
        Returns a value 0-10 where 0=very quiet, 10=very busy
        """
        # If cafe has vibe_index field, use it
        if hasattr(cafe, 'vibe_index') and cafe.vibe_index is not None:
            return cafe.vibe_index
        
        # Calculate from noise_level ratings if available
        try:
            avg_noise = cafe.ratings.aggregate(Avg('noise_level'))['noise_level__avg']
            if avg_noise:
                # Scale 1-5 ratings to 0-10
                return int(avg_noise * 2)
        except Exception as e:
            logger.debug(f"Could not calculate vibe from ratings: {e}")
        
        # Default to middle value (moderate)
        return 5
    
    def get_recommendations(self, user, cafes_queryset, limit=5):
        """
        Get personalized cafe recommendations for a user based on their onboarding preferences
        
        Args:
            user: Django User object
            cafes_queryset: QuerySet or list of Cafe objects (with distance already calculated)
            limit: Number of recommendations to return
            
        Returns:
            dict with recommendations, match scores, and reasoning
        """
        # Check cache first (cache for 2 hours since preferences may change)
        cache_key = f'recommendations_{user.id}_v2'
        cached_result = cache.get(cache_key)
        
        if cached_result:
            logger.info(f"Returning cached recommendations for user {user.id}")
            return cached_result
        
        # Get user preferences from onboarding
        try:
            preferences = user.preferences
            primary_activity = getattr(preferences, 'primary_activity', 'any')
            noise_preference = getattr(preferences, 'noise_preference', 'any')
            ambiance_preference = getattr(preferences, 'ambiance_preference', '')
            wifi_importance = getattr(preferences, 'wifi_importance', 'medium')
            seating_preference = getattr(preferences, 'seating_preference', 'any')
        except Exception as e:
            logger.warning(f"Could not get user preferences: {e}")
            primary_activity = "any"
            noise_preference = "any"
            ambiance_preference = ""
            wifi_importance = "medium"
            seating_preference = "any"
        
        # Get Google Places service to fetch reviews
        from .google_places_service import GooglePlacesService
        google_service = GooglePlacesService()
        
        # Prepare cafe data for AI with reviews
        cafe_data = []
        for cafe in list(cafes_queryset)[:20]:  # Limit to 20 cafes for token efficiency
            # Get Google reviews
            google_reviews = []
            if cafe.google_place_id:
                try:
                    reviews_raw = google_service.get_reviews(cafe.google_place_id)
                    google_reviews = [
                        {
                            'text': r.get('text', '')[:300],  # Limit review length
                            'rating': r.get('rating', 0)
                        }
                        for r in reviews_raw[:5]  # Top 5 Google reviews
                    ]
                except Exception as e:
                    logger.debug(f"Could not fetch Google reviews for cafe {cafe.id}: {e}")
            
            # Get Sippin app reviews
            sippin_reviews = []
            try:
                for review in cafe.reviews.all()[:5]:
                    sippin_reviews.append({
                        'text': review.text[:300] if hasattr(review, 'text') else ''
                    })
            except:
                pass
            
            # Get rating
            rating = 0
            if hasattr(cafe, 'google_rating') and cafe.google_rating:
                rating = float(cafe.google_rating)
            elif hasattr(cafe, 'rating') and cafe.rating:
                rating = float(cafe.rating)
            
            # Get detailed ratings breakdown from Sippin app
            try:
                ratings_breakdown = cafe.ratings.aggregate(
                    avg_noise=Avg('noise_level'),
                    avg_study=Avg('study_friendliness'),
                    avg_atmosphere=Avg('atmosphere'),
                    avg_wifi=Avg('wifi_quality'),
                    avg_coffee=Avg('coffee_quality'),
                    avg_service=Avg('service'),
                )
                
                noise_level = round(ratings_breakdown['avg_noise'], 1) if ratings_breakdown['avg_noise'] else None
                study_friendly = round(ratings_breakdown['avg_study'], 1) if ratings_breakdown['avg_study'] else None
                atmosphere = round(ratings_breakdown['avg_atmosphere'], 1) if ratings_breakdown['avg_atmosphere'] else None
                wifi = round(ratings_breakdown['avg_wifi'], 1) if ratings_breakdown['avg_wifi'] else None
                coffee_quality = round(ratings_breakdown['avg_coffee'], 1) if ratings_breakdown['avg_coffee'] else None
                service = round(ratings_breakdown['avg_service'], 1) if ratings_breakdown['avg_service'] else None
            except:
                noise_level = None
                study_friendly = None
                atmosphere = None
                wifi = None
                coffee_quality = None
                service = None
            
            # Get distance if available
            distance = getattr(cafe, 'distance', None)
            
            cafe_data.append({
                'id': cafe.id,
                'name': cafe.name,
                'address': cafe.address,
                'distance': distance,
                'vibe_index': self._get_vibe_index(cafe),
                'rating': rating,
                'price_level': getattr(cafe, 'price_level', 2),
                'noise_level': noise_level,
                'study_friendliness': study_friendly,
                'atmosphere': atmosphere,
                'wifi_quality': wifi,
                'coffee_quality': coffee_quality,
                'service': service,
                'google_reviews': google_reviews,
                'sippin_reviews': sippin_reviews,
            })
        
        # Create prompt with user preferences and cafe data
        prompt = self._create_recommendation_prompt(
            primary_activity=primary_activity,
            noise_preference=noise_preference,
            ambiance_preference=ambiance_preference,
            wifi_importance=wifi_importance,
            seating_preference=seating_preference,
            cafe_data=cafe_data,
            limit=limit
        )
        
        try:
            # Generate recommendations
            response = self.model.generate_content(prompt)
            result = self._parse_response(response.text, cafe_data)
            
            # Cache for 2 hours
            cache.set(cache_key, result, 60 * 60 * 2)
            
            logger.info(f"Generated new recommendations for user {user.id}")
            return result
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            # Return fallback recommendations
            return self._fallback_recommendations(cafes_queryset, limit)
    
    def get_cafe_vibe_summary(self, cafe, reviews=None, google_reviews=None):
        """
        Generate an AI summary of a cafe's vibe based on ratings and reviews
        
        Args:
            cafe: Cafe object
            reviews: Optional list of recent reviews from your app
            google_reviews: Optional list of Google reviews (dict with: author_name, rating, text, time)
            
        Returns:
            str: Vibe summary
        """
        cache_key = f'vibe_summary_{cafe.id}'
        cached_summary = cache.get(cache_key)
        
        if cached_summary:
            return cached_summary
        
        # Get aggregated rating data from user ratings (YOUR APP'S DATA)
        rating_data = {}
        try:
            ratings = cafe.ratings.aggregate(
                avg_coffee=Avg('coffee_quality'),
                avg_service=Avg('service'),
                avg_atmosphere=Avg('atmosphere'),
                avg_noise=Avg('noise_level'),
                avg_study=Avg('study_friendliness'),
                avg_wifi=Avg('wifi_quality'),
            )
            
            # Convert to readable format
            rating_data = {
                'coffee_quality': round(ratings['avg_coffee'], 1) if ratings['avg_coffee'] else None,
                'service': round(ratings['avg_service'], 1) if ratings['avg_service'] else None,
                'atmosphere': round(ratings['avg_atmosphere'], 1) if ratings['avg_atmosphere'] else None,
                'noise_level': round(ratings['avg_noise'], 1) if ratings['avg_noise'] else None,
                'study_friendliness': round(ratings['avg_study'], 1) if ratings['avg_study'] else None,
                'wifi_quality': round(ratings['avg_wifi'], 1) if ratings['avg_wifi'] else None,
            }
        except Exception as e:
            logger.debug(f"Could not get rating aggregates: {e}")
        
        # Get current crowdedness
        current_checkins = 0
        try:
            from django.utils import timezone
            from datetime import timedelta
            two_hours_ago = timezone.now() - timedelta(hours=2)
            current_checkins = cafe.checkins.filter(timestamp__gte=two_hours_ago).count()
        except Exception as e:
            logger.debug(f"Could not get check-in count: {e}")
        
        # Get vibe index
        vibe_index = self._get_vibe_index(cafe)
        
        # Get Google rating
        google_rating = None
        if hasattr(cafe, 'google_rating') and cafe.google_rating:
            google_rating = float(cafe.google_rating)
        
        # Prepare review texts from YOUR APP
        app_review_texts = []
        if reviews:
            for review in reviews[:10]:  # Last 10 reviews
                if hasattr(review, 'comment') and review.comment:
                    app_review_texts.append(f"- {review.comment}")
                elif hasattr(review, 'text') and review.text:
                    app_review_texts.append(f"- {review.text}")
        
        # Prepare Google reviews
        google_review_texts = []
        google_rating_avg = None
        if google_reviews:
            ratings_sum = 0
            ratings_count = 0
            
            for review in google_reviews[:10]:  # Last 10 Google reviews
                text = review.get('text', '').strip()
                rating = review.get('rating')
                author = review.get('author_name', 'Google user')
                
                if text:
                    google_review_texts.append(f"- [{rating}⭐] {text[:200]}{'...' if len(text) > 200 else ''}")
                
                if rating:
                    ratings_sum += rating
                    ratings_count += 1
            
            if ratings_count > 0:
                google_rating_avg = round(ratings_sum / ratings_count, 1)
        
        # Build detailed prompt with all available data
        prompt = f"""
Generate a brief, catchy vibe summary for this cafe in 2-3 sentences. Focus on the atmosphere, noise level, and what it's good for.

Cafe: {cafe.name}
Location: {cafe.address}

=== SIPPIN APP USER RATINGS (1-5 scale) ===
- Coffee Quality: {rating_data.get('coffee_quality', 'N/A')}/5
- Service: {rating_data.get('service', 'N/A')}/5
- Atmosphere: {rating_data.get('atmosphere', 'N/A')}/5
- Noise Level: {rating_data.get('noise_level', 'N/A')}/5 (1=very quiet, 5=very loud)
- Study Friendliness: {rating_data.get('study_friendliness', 'N/A')}/5
- WiFi Quality: {rating_data.get('wifi_quality', 'N/A')}/5

=== GOOGLE DATA ===
- Google Rating: {google_rating if google_rating else 'N/A'}/5
- Average from reviews: {google_rating_avg if google_rating_avg else 'N/A'}/5
- Number of Google reviews: {len(google_review_texts) if google_review_texts else 0}

=== CURRENT STATUS ===
- People currently here: {current_checkins}
- Vibe Index: {vibe_index}/10 (0=very quiet, 10=very busy/social)

=== SIPPIN APP REVIEWS ===
{chr(10).join(app_review_texts) if app_review_texts else "No reviews yet in Sippin app"}

=== GOOGLE REVIEWS ===
{chr(10).join(google_review_texts) if google_review_texts else "No Google reviews available"}

CRITICAL INSTRUCTIONS:
1. If Sippin ratings are N/A but Google reviews exist, ANALYZE the Google reviews to INFER:
   - Noise level (look for: "quiet", "loud", "busy", "peaceful", "crowded", "intimate", "bustling")
   - Study-friendliness (look for: "laptop", "work", "study", "WiFi", "focus", "meetings", "seating", "outlets")
   - Atmosphere (look for: "cozy", "modern", "hipster", "professional", "casual", "trendy")

2. Be CONFIDENT in your inferences when there are many Google reviews. Don't say "might" or "hard to know" - make educated assessments based on the review patterns.

3. When inferring from Google reviews, estimate ratings like this:
   - Noise Level: Look at context clues
     * Mentions "quiet", "peaceful", "calm", "library-like" → 1-2/5
     * Mentions "moderate", "conversational", "background music" → 3/5
     * Mentions "busy", "loud", "energetic", "bustling" → 4-5/5
   - Study Friendliness: 
     * Mentions "great for work", "laptops", "outlets", "WiFi", "productive" → 4-5/5
     * Mentions "comfortable seating", "can work here" → 3-4/5
     * Mentions "loud", "social scene", "no outlets", "limited seating" → 1-2/5

4. Your summary should:
   - Include an inferred/actual noise level rating (e.g., "noise: ~2/5" if inferred, "noise: 2/5" if from Sippin data)
   - State if it's good for studying/working or more social
   - Highlight what Google reviewers specifically praise or complain about

5. NEVER say phrases like:
   - "it's hard to know for sure"
   - "might suit your needs"
   - "could be worth checking out"
   - "since noise level and study friendliness are unknown"
   
   Instead, be confident: "Perfect for focused work sessions" or "Better for casual meetups than studying"

Good examples:
- "Peaceful tea sanctuary with minimal noise (~2/5) where Google reviewers love settling in with laptops for hours. Known for comfortable seating, strong WiFi, and meditative atmosphere perfect for deep work."
- "High-energy coffee shop with bustling atmosphere (~4/5 noise) that's great for casual meetings but challenging for concentration. Google reviews highlight excellent espresso and friendly baristas, though seating can be limited during peak hours."
- "Reliable Starbucks with predictable moderate noise (~3/5) and consistent WiFi. Reviewers mention it's decent for quick work sessions, though the vibe is more transactional than cozy."

Write your summary (no quotes, just the text):
"""
        
        try:
            response = self.model.generate_content(prompt)
            summary = response.text.strip()
            
            # Remove any quotes that Gemini might add
            summary = summary.strip('"\'')
            
            # Cache for 8 hours
            cache.set(cache_key, summary, 60 * 60 * 8)
            
            logger.info(f"Generated vibe summary for cafe {cafe.id}: {summary[:50]}...")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating vibe summary: {e}")
            
            # Smarter fallback with available data
            address_part = cafe.address.split(',')[0] if cafe.address else 'Pittsburgh'
            
            # Use vibe_index to infer noise if no ratings available
            if rating_data.get('noise_level'):
                noise_level = rating_data['noise_level']
            else:
                # Infer from vibe_index: 0-3=quiet, 4-6=moderate, 7-10=loud
                noise_level = (vibe_index / 10) * 5  # Convert to 1-5 scale
            
            noise_desc = "quiet" if noise_level <= 2 else "moderate" if noise_level <= 3.5 else "lively"
            
            # Study friendliness fallback
            if rating_data.get('study_friendliness'):
                study_desc = "great for studying" if rating_data['study_friendliness'] >= 4 else "good for casual work"
            elif google_rating and google_rating >= 4.0:
                study_desc = "well-reviewed and worth checking out for work"
            else:
                study_desc = "might work for casual visits"
            
            # Include Google rating if available
            rating_note = f" (rated {google_rating}⭐ on Google)" if google_rating else ""
            
            return f"A {noise_desc} cafe in {address_part}, {study_desc}{rating_note}."
    
    def get_similar_cafes(self, cafe, all_cafes, limit=3):
        """
        Find similar cafes using AI
        
        Args:
            cafe: The reference Cafe object
            all_cafes: QuerySet of all cafes
            limit: Number of similar cafes to return
            
        Returns:
            list of similar Cafe objects
        """
        cache_key = f'similar_cafes_{cafe.id}'
        cached_result = cache.get(cache_key)
        
        if cached_result:
            return cached_result
        
        # Get vibe index for reference cafe
        vibe_index = self._get_vibe_index(cafe)
        
        # Get rating
        rating = 0
        if hasattr(cafe, 'google_rating') and cafe.google_rating:
            rating = float(cafe.google_rating)
        elif hasattr(cafe, 'rating') and cafe.rating:
            rating = float(cafe.rating)
        
        # Prepare cafe data
        cafes_data = []
        for c in all_cafes.exclude(id=cafe.id)[:15]:
            c_rating = 0
            if hasattr(c, 'google_rating') and c.google_rating:
                c_rating = float(c.google_rating)
            elif hasattr(c, 'rating') and c.rating:
                c_rating = float(c.rating)
                
            cafes_data.append({
                'id': c.id,
                'name': c.name,
                'vibe_index': self._get_vibe_index(c),
                'rating': c_rating,
            })
        
        prompt = f"""
        Given this cafe:
        - Name: {cafe.name}
        - Vibe Index: {vibe_index}/10
        - Rating: {rating}/5
        
        From these cafes, recommend the {limit} most similar ones:
        {json.dumps(cafes_data, indent=2)}
        
        Consider:
        - Similar vibe index (quiet vs busy)
        - Similar ratings
        - Complementary atmospheres
        
        Respond with ONLY a JSON array of cafe IDs (numbers only):
        [id1, id2, id3]
        """
        
        try:
            response = self.model.generate_content(prompt)
            # Parse the response to get IDs
            response_text = response.text.strip()
            
            # Try to extract JSON array
            if '[' in response_text and ']' in response_text:
                start = response_text.find('[')
                end = response_text.rfind(']') + 1
                json_str = response_text[start:end]
                similar_ids = json.loads(json_str)
            else:
                similar_ids = json.loads(response_text)
            
            # Get the actual cafe objects
            similar_cafes = []
            for cafe_id in similar_ids[:limit]:
                try:
                    similar_cafe = all_cafes.get(id=cafe_id)
                    similar_cafes.append(similar_cafe)
                except Exception as e:
                    logger.debug(f"Could not find cafe {cafe_id}: {e}")
                    continue
            
            # Cache for 8 hours
            cache.set(cache_key, similar_cafes, 60 * 60 * 8)
            
            return similar_cafes
        except Exception as e:
            logger.error(f"Error finding similar cafes: {e}")
            # Fallback: return highly rated cafes
            return list(all_cafes.exclude(id=cafe.id).order_by('-google_rating')[:limit])
    
    def _create_recommendation_prompt(self, primary_activity, noise_preference, ambiance_preference, 
                                     wifi_importance, seating_preference, cafe_data, limit):
        """Create the prompt for Gemini with user preferences and cafe data including reviews"""
        
        # Map activity codes to descriptions
        activity_map = {
            'work': 'working on laptop/getting work done',
            'study': 'studying with books/materials',
            'chat': 'chatting with friends/socializing',
            'read': 'reading quietly',
            'any': 'any activity'
        }
        activity_desc = activity_map.get(primary_activity, primary_activity)
        
        return f"""
You are an expert cafe matchmaker. A user completed an onboarding quiz with these preferences:

=== USER PREFERENCES ===
- Primary Activity: {activity_desc}
- Noise Preference: {noise_preference} (quiet, moderate, busy)
- Ambiance Preference: {ambiance_preference}
- WiFi Importance: {wifi_importance} (low, medium, high)
- Seating Preference: {seating_preference}

=== AVAILABLE CAFES WITH REVIEWS ===
{json.dumps(cafe_data, indent=2)}

=== YOUR TASK ===
Analyze BOTH the Sippin app ratings AND the Google/Sippin reviews to find the top {limit} cafes that best match this user's preferences.

CRITICAL ANALYSIS INSTRUCTIONS:
1. **Read the reviews carefully** - they contain crucial information about:
   - Actual noise levels ("quiet corner", "bustling atmosphere", "hard to concentrate")
   - Work-friendliness ("great for laptops", "plenty of outlets", "limited seating")
   - Ambiance ("cozy", "modern", "industrial", "intimate")
   - WiFi quality ("strong WiFi", "spotty connection", "no WiFi")

2. **Prioritize review insights over missing ratings**:
   - If study_friendliness is N/A but reviews mention "perfect for work", infer high study-friendliness
   - If noise_level is N/A but reviews say "peaceful" or "loud", use that information
   - Look for patterns across multiple reviews

3. **Match score calculation** (0-100):
   - Start with base compatibility score
   - Add points for direct matches (e.g., user wants quiet + reviews confirm it's quiet)
   - Subtract points for mismatches (e.g., user wants WiFi + reviews say "no WiFi")
   - Consider distance (closer cafes get slight bonus)
   - Factor in overall rating quality

4. **Reasoning must reference the reviews**:
   - Good: "Reviewers consistently mention the peaceful atmosphere and excellent WiFi, perfect for your focus needs"
   - Bad: "This cafe has good ratings" (too generic)

=== RESPONSE FORMAT ===
Respond in this EXACT JSON format:
{{
    "recommendations": [
        {{
            "cafe_id": 123,
            "match_score": 92,
            "reason": "One sentence explaining why this matches their preferences, referencing specific review insights"
        }}
    ]
}}

Requirements:
- Return exactly {limit} recommendations
- Match scores must be between 0-100
- Reasons must be specific and reference actual review content or ratings
- Sort by match_score (highest first)
- Valid JSON only, no extra text
"""
    
    def _parse_response(self, response_text, cafe_data):
        """Parse Gemini's JSON response with match scores"""
        try:
            # Extract JSON from response (in case there's extra text)
            start = response_text.find('{')
            end = response_text.rfind('}') + 1
            json_str = response_text[start:end]
            
            data = json.loads(json_str)
            
            # Map cafe IDs to actual cafe data
            cafe_map = {c['id']: c for c in cafe_data}
            
            recommendations = []
            for rec in data.get('recommendations', []):
                cafe_id = rec.get('cafe_id')
                if cafe_id in cafe_map:
                    recommendations.append({
                        'cafe': cafe_map[cafe_id],
                        'match_score': rec.get('match_score', 75),
                        'reason': rec.get('reason', 'Great match for your preferences'),
                        'distance': cafe_map[cafe_id].get('distance', 0),
                    })
            
            return {
                'recommendations': recommendations,
                'generated_at': 'now'
            }
        except Exception as e:
            logger.error(f"Error parsing AI response: {e}")
            logger.error(f"Response text: {response_text}")
            raise
    
    def _fallback_recommendations(self, cafes_queryset, limit):
        """Fallback recommendations if AI fails"""
        cafes = list(cafes_queryset[:limit])
        
        return {
            'recommendations': [
                {
                    'cafe': {
                        'id': c.id,
                        'name': c.name,
                        'address': c.address,
                        'vibe_index': self._get_vibe_index(c),
                        'rating': float(c.google_rating) if hasattr(c, 'google_rating') and c.google_rating else (float(c.rating) if hasattr(c, 'rating') and c.rating else 4.0),
                    },
                    'match_score': 70,
                    'reason': 'Highly rated cafe nearby',
                    'distance': getattr(c, 'distance', 0),
                }
                for c in cafes
            ],
            'generated_at': 'fallback'
        }


# Create singleton instance
recommendation_service = CafeRecommendationService()