"""
Pydantic models for API requests and responses
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

class PreferenceCategory(str, Enum):
    ACTIVITY = "activity"
    REGION = "region"
    SEASON = "season"
    DURATION = "duration"
    BUDGET = "budget"
    FITNESS = "fitness"
    GROUP_TYPE = "group_type"

class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str = Field(..., description="User message")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for context")
    preferences: Optional[Dict[str, Any]] = Field(default_factory=dict, description="User preferences")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "message": "Plan a 10-day trek in Annapurna region",
                "preferences": {
                    "duration": "10 days",
                    "budget": "mid-range",
                    "fitness": "moderate"
                }
            }]
        }
    }

class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str = Field(..., description="Assistant response")
    conversation_id: str = Field(..., description="Conversation ID")
    sources: List[str] = Field(default_factory=list, description="Information sources")
    suggestions: List[str] = Field(default_factory=list, description="Follow-up suggestions")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "response": "For a 10-day Annapurna trek, I recommend the Ghorepani Poon Hill circuit...",
                "conversation_id": "conv_123",
                "sources": ["Nepal Tourism Board", "Annapurna Conservation Area"],
                "suggestions": ["Would you like details on permits?", "Shall I create a day-by-day itinerary?"],
                "metadata": {
                    "estimated_cost": "$500-$800",
                    "best_season": "Spring and Autumn",
                    "difficulty": "Moderate"
                }
            }]
        }
    }

class ItineraryRequest(BaseModel):
    """Request model for itinerary generation"""
    start_date: str = Field(..., description="Trip start date (YYYY-MM-DD)")
    duration: str = Field(..., description="Trip duration (e.g., '10 days')")
    focus: str = Field(..., description="Trip focus (trekking, cultural, etc.)")
    preferences: Dict[str, Any] = Field(default_factory=dict, description="User preferences")
    include_cost: bool = Field(True, description="Include cost estimates")
    include_logistics: bool = Field(True, description="Include logistics information")

class DayPlan(BaseModel):
    """Model for daily itinerary"""
    day: int = Field(..., description="Day number")
    title: str = Field(..., description="Day title")
    activities: List[str] = Field(..., description="List of activities")
    accommodation: str = Field(..., description="Accommodation type/location")
    meals: str = Field(..., description="Meals included")
    travel_time: str = Field(..., description="Estimated travel time")
    highlight: str = Field(..., description="Day highlight")

class ItineraryResponse(BaseModel):
    """Response model for itinerary generation"""
    title: str = Field(..., description="Itinerary title")
    duration: str = Field(..., description="Total duration")
    focus: str = Field(..., description="Trip focus")
    total_cost: str = Field(..., description="Estimated total cost")
    days: List[DayPlan] = Field(..., description="Day-by-day plan")
    cost_breakdown: Dict[str, float] = Field(default_factory=dict, description="Cost breakdown by category")
    packing_list: Dict[str, List[str]] = Field(default_factory=dict, description="Packing list by category")
    important_notes: List[str] = Field(default_factory=list, description="Important notes")
    
    model_config = {
        "json_schema_extra": {
            "examples": [{
                "title": "Annapurna Circuit - 10 Day Trek",
                "duration": "10 days",
                "focus": "Trekking",
                "total_cost": "$800-$1200",
                "days": [
                    {
                        "day": 1,
                        "title": "Kathmandu to Besishahar",
                        "activities": ["Flight to Pokhara", "Drive to Besishahar", "Trek preparation"],
                        "accommodation": "Teahouse in Besishahar",
                        "meals": "Breakfast, Lunch, Dinner",
                        "travel_time": "6-7 hours",
                        "highlight": "First views of Annapurna range"
                    }
                ],
                "cost_breakdown": {
                    "Accommodation": 300,
                    "Food": 200,
                    "Permits": 50,
                    "Transport": 150,
                    "Guide/Porter": 300
                },
                "packing_list": {
                    "Clothing": ["Hiking boots", "Thermal layers", "Waterproof jacket"],
                    "Equipment": ["Backpack", "Sleeping bag", "Trekking poles"]
                },
                "important_notes": [
                    "Acclimatize properly to avoid altitude sickness",
                    "Carry enough cash as ATMs are limited on the trail"
                ]
            }]
        }
    }

class DestinationInfo(BaseModel):
    """Model for destination information"""
    name: str = Field(..., description="Destination name")
    region: str = Field(..., description="Region")
    type: str = Field(..., description="Destination type (trekking, cultural, etc.)")
    best_season: str = Field(..., description="Best time to visit")
    difficulty: str = Field(..., description="Difficulty level")
    highlights: List[str] = Field(..., description="Key highlights")
    estimated_cost: str = Field(..., description="Estimated daily cost")

class SearchRequest(BaseModel):
    """Request model for search endpoint"""
    query: str = Field(..., description="Search query")
    filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Search filters")
    limit: int = Field(10, description="Maximum results to return")

class SearchResult(BaseModel):
    """Model for search results"""
    title: str = Field(..., description="Result title")
    content: str = Field(..., description="Content snippet")
    source: str = Field(..., description="Source URL or name")
    relevance_score: float = Field(..., description="Relevance score (0-1)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(default_factory=datetime.now, description="Current timestamp")
    version: str = Field(..., description="API version")
    components: Dict[str, str] = Field(default_factory=dict, description="Component statuses")