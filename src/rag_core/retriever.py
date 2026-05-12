"""
Multi-stage retriever for Nepal tourism RAG system
"""
import logging
from typing import List, Dict, Any, Optional
from enum import Enum
import numpy as np
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from datetime import datetime

logger = logging.getLogger(__name__)

class PreferenceCategory(Enum):
    ACTIVITY = "activity"
    REGION = "region"
    SEASON = "season"
    DURATION = "duration"
    BUDGET = "budget"
    FITNESS = "fitness"
    GROUP_TYPE = "group_type"

class MultiStageRetriever:
    """Advanced retriever with multi-stage filtering"""
    
    def __init__(self, persist_directory: str = "./data/chroma_db"):
        self.persist_directory = persist_directory
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize ChromaDB client with telemetry disabled
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Collection for tourism data
        self.collection = self.client.get_or_create_collection(
            name="nepal_tourism",
            metadata={"description": "Nepal tourism knowledge base"}
        )
        
        # Preference mappings
        self.preference_mappings = {
            PreferenceCategory.ACTIVITY: {
                "trekking": ["trek", "hike", "mountain", "peak"],
                "cultural": ["culture", "temple", "heritage", "historical"],
                "adventure": ["adventure", "rafting", "paragliding", "bungee"],
                "wildlife": ["safari", "wildlife", "jungle", "animals"],
                "spiritual": ["pilgrimage", "meditation", "yoga", "spiritual"]
            },
            PreferenceCategory.REGION: {
                "kathmandu": ["kathmandu", "patan", "bhaktapur"],
                "pokhara": ["pokhara", "annapurna", "fewa"],
                "chitwan": ["chitwan", "terai", "jungle"],
                "everest": ["everest", "sagarmatha", "lukla", "namche"],
                "annapurna": ["annapurna", "ghorepani", "poonhill"],
                "lumbini": ["lumbini", "buddha", "birthplace"]
            },
            PreferenceCategory.SEASON: {
                "spring": ["spring", "march", "april", "may"],
                "summer": ["summer", "monsoon", "june", "july", "august"],
                "autumn": ["autumn", "fall", "september", "october", "november"],
                "winter": ["winter", "december", "january", "february"]
            },
            PreferenceCategory.BUDGET: {
                "budget": ["budget", "cheap", "economy", "low cost"],
                "mid_range": ["mid", "standard", "moderate"],
                "luxury": ["luxury", "premium", "deluxe", "high end"]
            },
            PreferenceCategory.FITNESS: {
                "beginner": ["easy", "beginner", "family", "light"],
                "moderate": ["moderate", "average", "medium"],
                "advanced": ["difficult", "challenging", "strenuous", "expert"]
            }
        }
    
    def extract_preferences(self, query: str, conversation_history: List[Dict] = None) -> Dict[PreferenceCategory, List[str]]:
        """Extract user preferences from query and history"""
        preferences = {category: [] for category in PreferenceCategory}
        
        # Analyze query
        query_lower = query.lower()
        
        # Extract activity preferences
        for activity, keywords in self.preference_mappings[PreferenceCategory.ACTIVITY].items():
            if any(keyword in query_lower for keyword in keywords):
                preferences[PreferenceCategory.ACTIVITY].append(activity)
        
        # Extract region preferences
        for region, keywords in self.preference_mappings[PreferenceCategory.REGION].items():
            if any(keyword in query_lower for keyword in keywords):
                preferences[PreferenceCategory.REGION].append(region)
        
        # Extract season preferences
        for season, keywords in self.preference_mappings[PreferenceCategory.SEASON].items():
            if any(keyword in query_lower for keyword in keywords):
                preferences[PreferenceCategory.SEASON].append(season)
        
        # Extract budget preferences
        for budget, keywords in self.preference_mappings[PreferenceCategory.BUDGET].items():
            if any(keyword in query_lower for keyword in keywords):
                preferences[PreferenceCategory.BUDGET].append(budget)
        
        # Extract fitness preferences
        for fitness, keywords in self.preference_mappings[PreferenceCategory.FITNESS].items():
            if any(keyword in query_lower for keyword in keywords):
                preferences[PreferenceCategory.FITNESS].append(fitness)
        
        # Extract duration (simple pattern matching)
        duration_patterns = [
            (r'(\d+)\s*day', 'duration'),
            (r'(\d+)\s*week', 'duration'),
            (r'(\d+)\s*month', 'duration'),
            (r'(\d+)-(\d+)\s*days?', 'duration_range')
        ]
        
        for pattern, pattern_type in duration_patterns:
            import re
            matches = re.findall(pattern, query_lower)
            if matches:
                if pattern_type == 'duration':
                    preferences[PreferenceCategory.DURATION] = [f"{match[0]} days" for match in matches]
                else:
                    preferences[PreferenceCategory.DURATION] = [f"{matches[0][0]}-{matches[0][1]} days"]
        
        # Check conversation history for additional preferences
        if conversation_history:
            for message in conversation_history[-5:]:  # Last 5 messages
                if message.get("role") == "user":
                    history_query = message.get("content", "").lower()
                    # Add any additional preferences from history
                    for category in PreferenceCategory:
                        if category in self.preference_mappings:
                            for key, keywords in self.preference_mappings[category].items():
                                if any(keyword in history_query for keyword in keywords):
                                    if key not in preferences[category]:
                                        preferences[category].append(key)
        
        # If no specific preferences detected, set defaults
        if not preferences[PreferenceCategory.ACTIVITY]:
            preferences[PreferenceCategory.ACTIVITY] = ["general"]
        if not preferences[PreferenceCategory.SEASON]:
            # Default to current season
            current_month = datetime.now().month
            if current_month in [3, 4, 5]:
                preferences[PreferenceCategory.SEASON] = ["spring"]
            elif current_month in [6, 7, 8]:
                preferences[PreferenceCategory.SEASON] = ["summer"]
            elif current_month in [9, 10, 11]:
                preferences[PreferenceCategory.SEASON] = ["autumn"]
            else:
                preferences[PreferenceCategory.SEASON] = ["winter"]
        
        logger.debug(f"Extracted preferences: {preferences}")
        return preferences
    
    def multi_stage_retrieval(self, 
                             query: str, 
                             preferences: Dict[PreferenceCategory, List[str]],
                             n_results: int = 10,
                             apply_filters: bool = True) -> List[Dict[str, Any]]:
        """Perform multi-stage retrieval with preference filtering"""
        
        # Stage 1: Semantic search with embeddings
        query_embedding = self.embedding_model.encode(query).tolist()
        
        # Get initial results
        initial_results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results * 3,  # Get more for filtering
            include=["documents", "metadatas", "distances"]
        )
        
        if not initial_results['documents']:
            return []
        
        # Prepare results
        results = []
        for i in range(len(initial_results['documents'][0])):
            result = {
                "document": initial_results['documents'][0][i],
                "metadata": initial_results['metadatas'][0][i],
                "distance": initial_results['distances'][0][i],
                "score": 1.0 / (1.0 + initial_results['distances'][0][i])  # Convert to similarity score
            }
            results.append(result)
        
        # Stage 2: Preference-based filtering and re-ranking
        if apply_filters and any(preferences.values()):
            filtered_results = self.filter_by_preferences(results, preferences)
            
            # Stage 3: Re-rank based on preference matching
            re_ranked = self.re_rank_by_preferences(filtered_results, preferences)
            
            # Stage 4: Take top n results
            final_results = re_ranked[:n_results]
        else:
            # Sort by similarity score if no filtering
            results.sort(key=lambda x: x["score"], reverse=True)
            final_results = results[:n_results]
        
        # Stage 5: Add context and enrich results
        enriched_results = self.enrich_results(final_results, query, preferences)
        
        return enriched_results
    
    def filter_by_preferences(self, 
                            results: List[Dict], 
                            preferences: Dict[PreferenceCategory, List[str]]) -> List[Dict]:
        """Filter results based on user preferences"""
        filtered = []
        
        for result in results:
            metadata = result["metadata"]
            document_text = result["document"].lower()
            
            match_score = 0
            total_preferences = 0
            
            # Check each preference category
            for category, pref_values in preferences.items():
                if not pref_values:
                    continue
                
                total_preferences += 1
                
                if category == PreferenceCategory.ACTIVITY:
                    # Check activity in metadata or document
                    doc_activities = metadata.get("activities", [])
                    if isinstance(doc_activities, str):
                        doc_activities = [doc_activities.lower()]
                    
                    # Also check document text
                    for activity in pref_values:
                        # Skip 'general' activity
                        if activity == 'general':
                            continue
                        if activity in self.preference_mappings[category]:
                            if (activity in doc_activities or 
                                any(keyword in document_text for keyword in 
                                    self.preference_mappings[category][activity])):
                                match_score += 1
                                break
                
                elif category == PreferenceCategory.REGION:
                    doc_regions = metadata.get("regions", [])
                    if isinstance(doc_regions, str):
                        doc_regions = [doc_regions.lower()]
                    
                    for region in pref_values:
                        if (region in doc_regions or
                            any(keyword in document_text for keyword in
                                self.preference_mappings[category][region])):
                            match_score += 1
                            break
                
                elif category == PreferenceCategory.SEASON:
                    doc_seasons = metadata.get("seasons", [])
                    if isinstance(doc_seasons, str):
                        doc_seasons = [doc_seasons.lower()]
                    
                    for season in pref_values:
                        if (season in doc_seasons or
                            any(keyword in document_text for keyword in
                                self.preference_mappings[category][season])):
                            match_score += 1
                            break
                
                elif category == PreferenceCategory.DURATION:
                    # Check if duration matches
                    doc_duration = metadata.get("duration", "")
                    if doc_duration:
                        for pref_duration in pref_values:
                            if pref_duration in doc_duration.lower():
                                match_score += 1
                                break
                
                elif category == PreferenceCategory.BUDGET:
                    doc_budget = metadata.get("budget", "").lower()
                    if doc_budget:
                        for budget in pref_values:
                            if budget in doc_budget:
                                match_score += 1
                                break
                
                elif category == PreferenceCategory.FITNESS:
                    doc_fitness = metadata.get("difficulty", "").lower()
                    if doc_fitness:
                        for fitness in pref_values:
                            if fitness in doc_fitness:
                                match_score += 1
                                break
            
            # Calculate match ratio
            if total_preferences > 0:
                match_ratio = match_score / total_preferences
                # Only include results that match at least some preferences
                if match_ratio >= 0.3:  # At least 30% match
                    result["preference_match"] = match_ratio
                    filtered.append(result)
        
        return filtered
    
    def re_rank_by_preferences(self, 
                              results: List[Dict], 
                              preferences: Dict[PreferenceCategory, List[str]]) -> List[Dict]:
        """Re-rank results based on preference matching"""
        if not results:
            return []
        
        for result in results:
            # Combine semantic score with preference match
            semantic_score = result.get("score", 0)
            preference_match = result.get("preference_match", 0)
            
            # Weighted combination (70% semantic, 30% preference)
            combined_score = (0.7 * semantic_score) + (0.3 * preference_match)
            result["combined_score"] = combined_score
        
        # Sort by combined score
        results.sort(key=lambda x: x["combined_score"], reverse=True)
        return results
    
    def enrich_results(self, 
                      results: List[Dict], 
                      query: str, 
                      preferences: Dict[PreferenceCategory, List[str]]) -> List[Dict]:
        """Enrich results with additional context and information"""
        enriched = []
        
        for result in results:
            metadata = result["metadata"]
            document = result["document"]
            
            # Extract key information
            key_info = {
                "title": metadata.get("title", "Untitled"),
                "url": metadata.get("url", ""),
                "summary": self.extract_summary(document, query),
                "relevance_factors": self.extract_relevance_factors(document, preferences),
                "actionable_items": self.extract_actionable_items(document),
                "seasonal_notes": metadata.get("seasonal_notes", ""),
                "estimated_cost": metadata.get("estimated_cost", ""),
                "time_required": metadata.get("time_required", ""),
                "difficulty": metadata.get("difficulty", ""),
                "best_for": metadata.get("best_for", [])
            }
            
            # Add to result
            result["enriched_info"] = key_info
            enriched.append(result)
        
        return enriched
    
    def extract_summary(self, document: str, query: str) -> str:
        """Extract a relevant summary from the document"""
        # Simple approach: take first 200 characters
        if len(document) <= 300:
            return document
        
        # Try to find sentences containing query keywords
        import re
        sentences = re.split(r'[.!?]+', document)
        query_keywords = query.lower().split()
        
        relevant_sentences = []
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in query_keywords):
                relevant_sentences.append(sentence.strip())
        
        if relevant_sentences:
            return " ".join(relevant_sentences[:3])[:300] + "..."
        
        # Fallback to beginning of document
        return document[:300] + "..."
    
    def extract_relevance_factors(self, 
                                document: str, 
                                preferences: Dict[PreferenceCategory, List[str]]) -> List[str]:
        """Extract factors that make this document relevant"""
        factors = []
        document_lower = document.lower()
        
        for category, pref_values in preferences.items():
            if not pref_values:
                continue
            
            if category in self.preference_mappings:
                for pref_value in pref_values:
                    if pref_value in self.preference_mappings[category]:
                        keywords = self.preference_mappings[category][pref_value]
                        if any(keyword in document_lower for keyword in keywords):
                            factors.append(f"Matches {pref_value} {category.value}")
        
        return factors
    
    def extract_actionable_items(self, document: str) -> List[str]:
        """Extract actionable items from document"""
        actionable_items = []
        
        # Look for actionable patterns
        patterns = [
            r'(?:book|reserve).*?(?:hotel|flight|tour|guide)',
            r'(?:apply for|get).*?(?:visa|permit)',
            r'(?:pack|bring).*?(?:warm clothes|gear|equipment)',
            r'(?:hire|rent).*?(?:porter|guide|equipment)',
            r'(?:visit|see|explore).*?(?:temple|park|museum)'
        ]
        
        import re
        for pattern in patterns:
            matches = re.findall(pattern, document, re.IGNORECASE)
            actionable_items.extend(matches)
        
        return list(set(actionable_items))[:5]  # Return unique items, max 5
    
    def get_clarifying_questions(self, 
                               preferences: Dict[PreferenceCategory, List[str]]) -> List[str]:
        """Generate clarifying questions based on missing preferences"""
        questions = []
        
        # Check for missing important preferences
        if not preferences.get(PreferenceCategory.DURATION):
            questions.append("How many days do you have for your trip?")
        
        if not preferences.get(PreferenceCategory.BUDGET):
            questions.append("What's your budget range? (budget/mid-range/luxury)")
        
        if not preferences.get(PreferenceCategory.FITNESS):
            questions.append("What's your fitness level? (beginner/moderate/advanced)")
        
        if len(preferences.get(PreferenceCategory.ACTIVITY, [])) > 1:
            questions.append("Which activity is your top priority?")
        
        # If too vague, ask for more specifics
        if (len(preferences.get(PreferenceCategory.ACTIVITY, [])) == 1 and 
            preferences[PreferenceCategory.ACTIVITY][0] == "general"):
            questions.append("What type of experience are you looking for? (Trekking/Cultural/Adventure/Wildlife)")
        
        return questions[:3]  # Max 3 questions

# Example usage
if __name__ == "__main__":
    # Initialize retriever
    retriever = MultiStageRetriever()
    
    # Example query
    query = "I want to go trekking in Nepal for about 10 days in October"
    
    # Extract preferences
    preferences = retriever.extract_preferences(query)
    
    print("Extracted Preferences:")
    for category, values in preferences.items():
        if values:
            print(f"{category.value}: {values}")
    
    # Get clarifying questions
    questions = retriever.get_clarifying_questions(preferences)
    if questions:
        print("\nClarifying Questions:")
        for q in questions:
            print(f"- {q}")
    
    # Perform retrieval
    results = retriever.multi_stage_retrieval(query, preferences, n_results=5)
    
    print(f"\nFound {len(results)} relevant results:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result['enriched_info']['title']}")
        print(f"   Summary: {result['enriched_info']['summary']}")
        print(f"   Relevance: {result['enriched_info']['relevance_factors']}")