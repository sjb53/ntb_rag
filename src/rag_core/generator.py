"""
Response generator using LLM for Nepal Tourism RAG system
"""
import logging
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class ResponseGenerator:
    """Generate responses using LLM with retrieved context"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "mixtral-8x7b-32768"):
        """
        Initialize response generator
        
        Args:
            api_key: API key for LLM service (Groq)
            model: Model name to use
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.client = None
        
        # Initialize Groq client if API key is available
        if self.api_key:
            try:
                from groq import Groq
                self.client = Groq(api_key=self.api_key)
                logger.info(f"Initialized Groq client with model: {self.model}")
            except ImportError:
                logger.warning("Groq library not installed. Install with: pip install groq")
            except Exception as e:
                logger.error(f"Error initializing Groq client: {str(e)}")
    
    def check_llm_health(self) -> bool:
        """Check if LLM service is available"""
        return self.client is not None
    
    def generate_response(
        self,
        query: str,
        retrieved_results: List[Dict[str, Any]],
        preferences: Dict[str, Any],
        conversation_history: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate response using LLM with retrieved context
        
        Args:
            query: User query
            retrieved_results: Retrieved documents from vector DB
            preferences: User preferences
            conversation_history: Previous conversation context
            
        Returns:
            Dictionary containing response and metadata
        """
        # Build context from retrieved results
        context = self._build_context(retrieved_results)
        
        # Build prompt
        prompt = self._build_prompt(query, context, preferences)
        
        # Generate response
        if self.client:
            try:
                response = self._generate_with_groq(prompt)
            except Exception as e:
                logger.error(f"Error generating response with Groq: {str(e)}")
                response = self._generate_fallback_response(query, retrieved_results, preferences)
        else:
            logger.warning("LLM client not available, using fallback response")
            response = self._generate_fallback_response(query, retrieved_results, preferences)
        
        # Generate suggestions
        suggestions = self._generate_suggestions(query, preferences)
        
        return {
            "content": response,
            "conversation_id": conversation_history or f"conv_{datetime.now().timestamp()}",
            "suggestions": suggestions,
            "metadata": {
                "sources_used": len(retrieved_results),
                "preferences_applied": list(preferences.keys())
            }
        }
    
    def _build_context(self, retrieved_results: List[Dict[str, Any]]) -> str:
        """Build context string from retrieved results"""
        if not retrieved_results:
            return "No specific information found in the knowledge base."
        
        context_parts = []
        for i, result in enumerate(retrieved_results[:5], 1):
            doc = result.get("document", "")
            metadata = result.get("metadata", {})
            enriched = result.get("enriched_info", {})
            
            title = enriched.get("title", metadata.get("title", f"Source {i}"))
            summary = enriched.get("summary", doc[:300])
            
            context_parts.append(f"[Source {i}: {title}]\n{summary}\n")
        
        return "\n".join(context_parts)
    
    def _build_prompt(
        self,
        query: str,
        context: str,
        preferences: Dict[str, Any]
    ) -> str:
        """Build prompt for LLM"""
        pref_str = ", ".join([f"{k}: {v}" for k, v in preferences.items() if v])
        
        prompt = f"""You are an expert Nepal tourism guide assistant. Your role is to provide accurate, helpful, and personalized travel advice for Nepal.

User Preferences: {pref_str if pref_str else "Not specified"}

Context from Knowledge Base:
{context}

User Question: {query}

Instructions:
1. Provide a comprehensive, friendly, and informative response
2. Use the context from the knowledge base to ensure accuracy
3. Consider the user's preferences when making recommendations
4. Include practical tips and actionable advice
5. If the context doesn't contain enough information, acknowledge this and provide general guidance
6. Keep the response well-structured and easy to read
7. Include relevant details like costs, duration, difficulty, best seasons, etc.

Response:"""
        
        return prompt
    
    def _generate_with_groq(self, prompt: str) -> str:
        """Generate response using Groq API"""
        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert Nepal tourism guide with deep knowledge of trekking, culture, wildlife, and travel logistics in Nepal. Provide helpful, accurate, and personalized advice."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                temperature=0.7,
                max_tokens=1024,
                top_p=1,
                stream=False
            )
            
            return chat_completion.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Groq API error: {str(e)}")
            raise
    
    def _generate_fallback_response(
        self,
        query: str,
        retrieved_results: List[Dict[str, Any]],
        preferences: Dict[str, Any]
    ) -> str:
        """Generate fallback response when LLM is not available"""
        if not retrieved_results:
            return """I apologize, but I don't have specific information about that in my knowledge base. 
            
However, I can help you with:
- Planning trekking itineraries (Everest, Annapurna, Langtang, etc.)
- Cultural tours in Kathmandu Valley
- Wildlife safaris in Chitwan and Bardia
- Adventure activities in Pokhara
- Visa and permit information
- Best seasons to visit
- Budget planning

Please ask me about any of these topics!"""
        
        # Build response from retrieved results
        response_parts = [
            "Based on the information I have, here's what I can tell you:\n"
        ]
        
        for i, result in enumerate(retrieved_results[:3], 1):
            enriched = result.get("enriched_info", {})
            title = enriched.get("title", "Information")
            summary = enriched.get("summary", result.get("document", "")[:200])
            
            response_parts.append(f"{i}. **{title}**")
            response_parts.append(f"   {summary}\n")
        
        # Add preference-based advice
        if preferences.get("interests"):
            interests = preferences["interests"]
            if isinstance(interests, list):
                response_parts.append(f"\nBased on your interest in {', '.join(interests)}, I recommend exploring these options further.")
        
        return "\n".join(response_parts)
    
    def _generate_suggestions(
        self,
        query: str,
        preferences: Dict[str, Any]
    ) -> List[str]:
        """Generate follow-up suggestions"""
        suggestions = []
        
        query_lower = query.lower()
        
        # Suggest based on query content
        if "trek" in query_lower:
            suggestions.extend([
                "What's the best season for trekking?",
                "What permits do I need?",
                "Recommended trekking gear list"
            ])
        elif "kathmandu" in query_lower or "culture" in query_lower:
            suggestions.extend([
                "UNESCO World Heritage Sites in Kathmandu",
                "Best cultural festivals to attend",
                "Traditional Nepali cuisine to try"
            ])
        elif "cost" in query_lower or "budget" in query_lower:
            suggestions.extend([
                "Budget breakdown for 10-day trip",
                "Money-saving tips for Nepal",
                "Is tipping customary in Nepal?"
            ])
        else:
            suggestions.extend([
                "Tell me about popular trekking routes",
                "What are the must-visit places in Nepal?",
                "Best time to visit Nepal"
            ])
        
        return suggestions[:3]
    
    def generate_itinerary(
        self,
        start_date: str,
        duration: str,
        focus: str,
        preferences: Dict[str, Any],
        retrieved_docs: List[Dict[str, Any]],
        include_cost: bool = True,
        include_logistics: bool = True
    ) -> Dict[str, Any]:
        """
        Generate detailed itinerary
        
        Args:
            start_date: Trip start date
            duration: Trip duration
            focus: Trip focus (trekking, cultural, mixed, etc.)
            preferences: User preferences
            retrieved_docs: Retrieved relevant documents
            include_cost: Include cost estimates
            include_logistics: Include logistics details
            
        Returns:
            Detailed itinerary dictionary
        """
        # Parse duration
        days = self._parse_duration(duration)
        
        # Build context from retrieved docs
        context = self._build_context(retrieved_docs)
        
        # Generate itinerary using LLM if available
        if self.client:
            try:
                itinerary = self._generate_itinerary_with_llm(
                    start_date, days, focus, preferences, context
                )
                return itinerary
            except Exception as e:
                logger.error(f"Error generating itinerary with LLM: {str(e)}")
        
        # Fallback to template-based itinerary
        return self._generate_template_itinerary(
            start_date, days, focus, preferences, include_cost, include_logistics
        )
    
    def _parse_duration(self, duration: str) -> int:
        """Parse duration string to number of days"""
        import re
        match = re.search(r'(\d+)', duration)
        if match:
            return int(match.group(1))
        return 7  # Default to 7 days
    
    def _generate_itinerary_with_llm(
        self,
        start_date: str,
        days: int,
        focus: str,
        preferences: Dict[str, Any],
        context: str
    ) -> Dict[str, Any]:
        """Generate itinerary using LLM"""
        prompt = f"""Create a detailed {days}-day {focus} itinerary for Nepal starting from {start_date}.

User Preferences: {json.dumps(preferences, indent=2)}

Reference Information:
{context}

Generate a JSON response with the following structure:
{{
    "title": "Trip title",
    "duration": "{days} days",
    "focus": "{focus}",
    "total_cost": "Estimated cost range",
    "best_for": ["List of traveler types"],
    "days": [
        {{
            "day": 1,
            "title": "Day title",
            "activities": ["Activity 1", "Activity 2"],
            "accommodation": "Where to stay",
            "meals": "Meal plan",
            "travel_time": "Estimated travel time",
            "highlight": "Main highlight of the day"
        }}
    ]
}}

Ensure the itinerary is:
1. Realistic and well-paced
2. Considers travel time between locations
3. Includes rest days for trekking itineraries
4. Matches the user's preferences
5. Provides practical details"""
        
        try:
            response = self._generate_with_groq(prompt)
            
            # Try to parse JSON from response
            # Look for JSON block in response
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                itinerary = json.loads(json_match.group())
                return itinerary
            else:
                logger.warning("Could not parse JSON from LLM response")
                raise ValueError("Invalid JSON response")
                
        except Exception as e:
            logger.error(f"Error generating itinerary with LLM: {str(e)}")
            raise
    
    def _generate_template_itinerary(
        self,
        start_date: str,
        days: int,
        focus: str,
        preferences: Dict[str, Any],
        include_cost: bool,
        include_logistics: bool
    ) -> Dict[str, Any]:
        """Generate template-based itinerary"""
        # Simple template itinerary
        itinerary = {
            "title": f"{focus.title()} Adventure in Nepal - {days} Days",
            "duration": f"{days} days",
            "focus": focus,
            "total_cost": "$800-$1500" if include_cost else "",
            "best_for": [focus, "Adventure seekers"],
            "days": []
        }
        
        # Generate day-by-day plan
        start = datetime.fromisoformat(start_date)
        
        for day_num in range(1, days + 1):
            day_date = start + timedelta(days=day_num - 1)
            
            day = {
                "day": day_num,
                "date": day_date.strftime("%Y-%m-%d"),
                "title": f"Day {day_num} - {self._get_day_title(day_num, days, focus)}",
                "activities": self._get_day_activities(day_num, days, focus),
                "accommodation": self._get_accommodation(day_num, focus),
                "meals": "Breakfast, Lunch, Dinner",
                "travel_time": "2-4 hours",
                "highlight": self._get_day_highlight(day_num, focus)
            }
            
            itinerary["days"].append(day)
        
        return itinerary
    
    def _get_day_title(self, day: int, total_days: int, focus: str) -> str:
        """Get title for a specific day"""
        if day == 1:
            return "Arrival in Kathmandu"
        elif day == total_days:
            return "Departure"
        elif focus == "trekking":
            return f"Trek to Next Destination"
        elif focus == "cultural":
            return "Cultural Exploration"
        else:
            return "Exploration Day"
    
    def _get_day_activities(self, day: int, total_days: int, focus: str) -> List[str]:
        """Get activities for a specific day"""
        if day == 1:
            return [
                "Arrive at Tribhuvan International Airport",
                "Transfer to hotel",
                "Rest and acclimatize",
                "Evening orientation"
            ]
        elif day == total_days:
            return [
                "Final breakfast",
                "Last-minute shopping",
                "Transfer to airport",
                "Departure"
            ]
        else:
            if focus == "trekking":
                return [
                    "Early morning start",
                    "Trek through scenic trails",
                    "Lunch break at tea house",
                    "Arrive at destination",
                    "Evening rest"
                ]
            elif focus == "cultural":
                return [
                    "Visit UNESCO World Heritage Sites",
                    "Explore local markets",
                    "Traditional lunch",
                    "Museum or temple visit",
                    "Cultural performance"
                ]
            else:
                return [
                    "Morning exploration",
                    "Local activities",
                    "Lunch",
                    "Afternoon sightseeing",
                    "Evening leisure"
                ]
    
    def _get_accommodation(self, day: int, focus: str) -> str:
        """Get accommodation recommendation"""
        if focus == "trekking":
            return "Tea house / Lodge"
        elif focus == "luxury":
            return "5-star Hotel"
        else:
            return "3-star Hotel"
    
    def _get_day_highlight(self, day: int, focus: str) -> str:
        """Get highlight for the day"""
        highlights = {
            "trekking": "Stunning mountain views and local culture",
            "cultural": "Ancient temples and traditional architecture",
            "adventure": "Thrilling activities and natural beauty",
            "wildlife": "Exotic wildlife and jungle experience"
        }
        return highlights.get(focus, "Unique Nepal experience")
