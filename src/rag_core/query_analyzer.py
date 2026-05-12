"""
Query analyzer for extracting user preferences and intent
"""
import logging
import re
from typing import Dict, List, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class QueryAnalyzer:
    """Analyzes user queries to extract preferences and intent"""
    
    def __init__(self):
        self.preference_keywords = {
            "duration": {
                "patterns": [
                    r'(\d+)\s*(?:day|days)',
                    r'(\d+)\s*(?:week|weeks)',
                    r'(\d+)\s*(?:month|months)',
                    r'(\d+)-(\d+)\s*(?:day|days)'
                ],
                "keywords": ["duration", "long", "short", "quick", "extended"]
            },
            "interests": {
                "trekking": ["trek", "hike", "hiking", "mountain", "peak", "climb"],
                "cultural": ["culture", "temple", "heritage", "historical", "monastery", "durbar"],
                "adventure": ["adventure", "rafting", "paragliding", "bungee", "zip", "kayak"],
                "wildlife": ["safari", "wildlife", "jungle", "animals", "rhino", "tiger", "elephant"],
                "spiritual": ["pilgrimage", "meditation", "yoga", "spiritual", "buddha", "monastery"],
                "relaxation": ["relax", "spa", "peaceful", "calm", "quiet"]
            },
            "budget": {
                "budget": ["budget", "cheap", "economy", "low cost", "affordable", "backpack"],
                "mid-range": ["mid", "standard", "moderate", "average", "reasonable"],
                "luxury": ["luxury", "premium", "deluxe", "high end", "upscale", "5 star"]
            },
            "season": {
                "spring": ["spring", "march", "april", "may"],
                "summer": ["summer", "monsoon", "june", "july", "august"],
                "autumn": ["autumn", "fall", "september", "october", "november"],
                "winter": ["winter", "december", "january", "february"]
            },
            "fitness": {
                "beginner": ["easy", "beginner", "family", "light", "simple", "basic"],
                "moderate": ["moderate", "average", "medium", "intermediate"],
                "advanced": ["difficult", "challenging", "strenuous", "expert", "hard", "extreme"]
            },
            "group_type": {
                "solo": ["solo", "alone", "myself", "individual"],
                "couple": ["couple", "partner", "honeymoon", "romantic"],
                "family": ["family", "kids", "children", "parents"],
                "friends": ["friends", "group", "buddies"],
                "group": ["tour group", "organized"]
            }
        }
    
    def extract_preferences(self, query: str) -> Dict[str, Any]:
        """
        Extract user preferences from query
        
        Args:
            query: User query string
            
        Returns:
            Dictionary of extracted preferences
        """
        query_lower = query.lower()
        preferences = {}
        
        # Extract duration
        duration = self._extract_duration(query_lower)
        if duration:
            preferences["duration"] = duration
        
        # Extract interests
        interests = self._extract_interests(query_lower)
        if interests:
            preferences["interests"] = interests
        
        # Extract budget
        budget = self._extract_budget(query_lower)
        if budget:
            preferences["budget"] = budget
        
        # Extract season
        season = self._extract_season(query_lower)
        if season:
            preferences["season"] = season
        
        # Extract fitness level
        fitness = self._extract_fitness(query_lower)
        if fitness:
            preferences["fitness"] = fitness
        
        # Extract group type
        group_type = self._extract_group_type(query_lower)
        if group_type:
            preferences["group_type"] = group_type
        
        logger.debug(f"Extracted preferences from query: {preferences}")
        return preferences
    
    def _extract_duration(self, query: str) -> str:
        """Extract trip duration from query"""
        for pattern in self.preference_keywords["duration"]["patterns"]:
            match = re.search(pattern, query)
            if match:
                if len(match.groups()) == 1:
                    return f"{match.group(1)} days"
                elif len(match.groups()) == 2:
                    return f"{match.group(1)}-{match.group(2)} days"
        return ""
    
    def _extract_interests(self, query: str) -> List[str]:
        """Extract travel interests from query"""
        interests = []
        for interest, keywords in self.preference_keywords["interests"].items():
            if any(keyword in query for keyword in keywords):
                interests.append(interest)
        return interests
    
    def _extract_budget(self, query: str) -> str:
        """Extract budget preference from query"""
        for budget_type, keywords in self.preference_keywords["budget"].items():
            if any(keyword in query for keyword in keywords):
                return budget_type
        return ""
    
    def _extract_season(self, query: str) -> str:
        """Extract preferred season from query"""
        for season, keywords in self.preference_keywords["season"].items():
            if any(keyword in query for keyword in keywords):
                return season
        
        # If no explicit season mentioned, infer from current date
        current_month = datetime.now().month
        if current_month in [3, 4, 5]:
            return "spring"
        elif current_month in [6, 7, 8]:
            return "summer"
        elif current_month in [9, 10, 11]:
            return "autumn"
        else:
            return "winter"
    
    def _extract_fitness(self, query: str) -> str:
        """Extract fitness level from query"""
        for fitness_level, keywords in self.preference_keywords["fitness"].items():
            if any(keyword in query for keyword in keywords):
                return fitness_level
        return ""
    
    def _extract_group_type(self, query: str) -> str:
        """Extract group type from query"""
        for group, keywords in self.preference_keywords["group_type"].items():
            if any(keyword in query for keyword in keywords):
                return group
        return ""
    
    def analyze_intent(self, query: str) -> str:
        """
        Analyze the intent of the user query
        
        Args:
            query: User query string
            
        Returns:
            Intent type (itinerary, information, recommendation, etc.)
        """
        query_lower = query.lower()
        
        # Itinerary planning intent
        if any(word in query_lower for word in ["plan", "itinerary", "schedule", "trip plan", "route"]):
            return "itinerary_planning"
        
        # Information seeking intent
        if any(word in query_lower for word in ["what", "where", "when", "how", "tell me", "information"]):
            return "information_seeking"
        
        # Recommendation intent
        if any(word in query_lower for word in ["recommend", "suggest", "best", "top", "should i"]):
            return "recommendation"
        
        # Comparison intent
        if any(word in query_lower for word in ["compare", "difference", "versus", "vs", "better"]):
            return "comparison"
        
        # Booking/logistics intent
        if any(word in query_lower for word in ["book", "reserve", "permit", "visa", "ticket"]):
            return "booking_logistics"
        
        # Default to general query
        return "general_query"
