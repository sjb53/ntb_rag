"""
API routes for Nepal Tourism RAG Guide
"""
import logging
from fastapi import APIRouter, HTTPException, Depends, Query, BackgroundTasks
from typing import List, Optional
import asyncio

from src.api.models import (
    ChatRequest, ChatResponse, ItineraryRequest, ItineraryResponse,
    SearchRequest, SearchResult, DestinationInfo, HealthResponse
)
from src.rag_core.retriever import MultiStageRetriever
from src.rag_core.generator import ResponseGenerator
from src.rag_core.query_analyzer import QueryAnalyzer
from src.utils.logger import setup_logger

logger = setup_logger(__name__)
router = APIRouter()

# Initialize components
retriever = MultiStageRetriever()
generator = ResponseGenerator()
query_analyzer = QueryAnalyzer()

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    components = {
        "vector_database": "healthy" if retriever.client.heartbeat() else "unhealthy",
        "embedding_model": "healthy",
        "llm_service": "healthy" if generator.check_llm_health() else "unhealthy"
    }
    
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        components=components
    )

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Chat with the travel guide"""
    try:
        # Use retriever's extract_preferences instead of query_analyzer
        # This ensures compatibility with the retriever's preference format
        extracted_prefs = retriever.extract_preferences(request.message)
        
        # Merge with existing preferences (convert to dict format)
        all_preferences = {}
        for category, values in extracted_prefs.items():
            if values:
                all_preferences[category.value] = values
        
        # Add user-provided preferences
        all_preferences.update(request.preferences)
        
        # Get clarifying questions if needed
        clarifying_questions = retriever.get_clarifying_questions(extracted_prefs)
        
        if clarifying_questions and not request.conversation_id:
            # First interaction, ask clarifying questions
            return ChatResponse(
                response=f"To help plan your perfect Nepal adventure, I'd like to know:\n" +
                         "\n".join([f"- {q}" for q in clarifying_questions]),
                conversation_id="new_" + str(hash(request.message)),
                sources=[],
                suggestions=["Please answer these questions for better recommendations"],
                metadata={"clarifying_questions": clarifying_questions}
            )
        
        # Perform multi-stage retrieval
        results = retriever.multi_stage_retrieval(
            query=request.message,
            preferences=extracted_prefs,
            n_results=5
        )
        
        logger.info(f"Retrieved {len(results)} results for query: {request.message}")
        
        # Generate response
        response = generator.generate_response(
            query=request.message,
            retrieved_results=results,
            preferences=all_preferences,
            conversation_history=request.conversation_id
        )
        
        # Extract sources from results
        sources = []
        for result in results[:3]:  # Top 3 sources
            if "metadata" in result and "url" in result["metadata"]:
                sources.append(result["metadata"]["url"])
        return ChatResponse(
            response=response["content"],
            conversation_id=response.get("conversation_id", request.conversation_id or "new"),
            sources=sources,
            suggestions=response.get("suggestions", []),
            metadata=response.get("metadata", {})
        )
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate-itinerary", response_model=ItineraryResponse)
async def generate_itinerary(request: ItineraryRequest):
    """Generate detailed travel itinerary"""
    try:
        # Convert preferences for retrieval
        preferences_dict = {
            "duration": request.duration,
            "focus": request.focus,
            **request.preferences
        }
        
        # Search for relevant itineraries and information
        query = f"{request.duration} {request.focus} itinerary starting {request.start_date}"
        results = retriever.multi_stage_retrieval(
            query=query,
            preferences=preferences_dict,
            n_results=10
        )
        
        # Generate itinerary
        itinerary = generator.generate_itinerary(
            start_date=request.start_date,
            duration=request.duration,
            focus=request.focus,
            preferences=request.preferences,
            retrieved_docs=results,
            include_cost=request.include_cost,
            include_logistics=request.include_logistics
        )
        
        return ItineraryResponse(**itinerary)
        
    except Exception as e:
        logger.error(f"Error generating itinerary: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search", response_model=List[SearchResult])
async def search_tourism_info(request: SearchRequest):
    """Search tourism information"""
    try:
        # Perform search
        results = retriever.multi_stage_retrieval(
            query=request.query,
            preferences=request.filters,
            n_results=request.limit,
            apply_filters=bool(request.filters)
        )
        
        # Format results
        search_results = []
        for i, result in enumerate(results):
            metadata = result.get("metadata", {})
            search_results.append(
                SearchResult(
                    title=metadata.get("title", f"Result {i+1}"),
                    content=result.get("enriched_info", {}).get("summary", ""),
                    source=metadata.get("url", "Unknown source"),
                    relevance_score=result.get("combined_score", result.get("score", 0)),
                    metadata={
                        "type": metadata.get("type", "general"),
                        "region": metadata.get("region", ""),
                        "season": metadata.get("season", ""),
                        "difficulty": metadata.get("difficulty", "")
                    }
                )
            )
        
        return search_results
        
    except Exception as e:
        logger.error(f"Error in search: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/destinations", response_model=List[DestinationInfo])
async def get_destinations(
    region: Optional[str] = Query(None, description="Filter by region"),
    type: Optional[str] = Query(None, description="Filter by type"),
    season: Optional[str] = Query(None, description="Filter by season")
):
    """Get list of destinations with filters"""
    try:
        # Build query based on filters
        query_parts = []
        if region:
            query_parts.append(f"{region} region")
        if type:
            query_parts.append(f"{type} destination")
        if season:
            query_parts.append(f"{season} season")
        
        query = " ".join(query_parts) if query_parts else "popular destinations in Nepal"
        
        # Search for destinations
        filters = {}
        if region:
            filters["region"] = region.lower()
        if type:
            filters["type"] = type.lower()
        
        results = retriever.multi_stage_retrieval(
            query=query,
            preferences=filters,
            n_results=20
        )
        
        # Extract destination information
        destinations = []
        seen_destinations = set()
        
        for result in results:
            metadata = result.get("metadata", {})
            dest_name = metadata.get("destination") or metadata.get("title", "").split(" - ")[0]
            
            if dest_name and dest_name not in seen_destinations:
                seen_destinations.add(dest_name)
                
                destinations.append(
                    DestinationInfo(
                        name=dest_name,
                        region=metadata.get("region", "Nepal"),
                        type=metadata.get("type", "general"),
                        best_season=metadata.get("best_season", "Spring and Autumn"),
                        difficulty=metadata.get("difficulty", "Moderate"),
                        highlights=metadata.get("highlights", []),
                        estimated_cost=metadata.get("estimated_cost", "$30-$100 per day")
                    )
                )
        
        return destinations[:10]  # Limit to 10 results
        
    except Exception as e:
        logger.error(f"Error getting destinations: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/treks/{region}", response_model=List[DestinationInfo])
async def get_treks_by_region(region: str):
    """Get trekking routes by region"""
    try:
        # Search for treks in the specified region
        results = retriever.multi_stage_retrieval(
            query=f"trekking routes in {region} region Nepal",
            preferences={"activity": "trekking", "region": region.lower()},
            n_results=15
        )
        
        # Extract trek information
        treks = []
        seen_treks = set()
        
        for result in results:
            metadata = result.get("metadata", {})
            trek_name = metadata.get("trek_name") or metadata.get("title", "")
            
            if trek_name and trek_name not in seen_treks:
                seen_treks.add(trek_name)
                
                treks.append(
                    DestinationInfo(
                        name=trek_name,
                        region=region,
                        type="trekking",
                        best_season=metadata.get("best_season", "Spring and Autumn"),
                        difficulty=metadata.get("difficulty", "Moderate to Difficult"),
                        highlights=metadata.get("highlights", []),
                        estimated_cost=metadata.get("estimated_cost", "$25-$50 per day")
                    )
                )
        
        return treks
        
    except Exception as e:
        logger.error(f"Error getting treks for region {region}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/update-knowledge-base")
async def update_knowledge_base(background_tasks: BackgroundTasks):
    """Trigger knowledge base update (background task)"""
    try:
        from src.data_pipeline.scraper import NepalTourismScraper
        from src.vector_db.database_manager import VectorDBManager
        
        async def update_task():
            """Background task to update knowledge base"""
            logger.info("Starting knowledge base update...")
            
            # Scrape new data
            scraper = NepalTourismScraper([
                "https://www.welcomenepal.com",
                "https://www.nepaltourismboard.org.np"
            ])
            
            data = await scraper.run()
            scraper.save_data("data/latest_scraped.json")
            
            # Update vector database
            VectorDBManager.update_collection(data)
            
            logger.info("Knowledge base update completed")
        
        # Add to background tasks
        background_tasks.add_task(update_task)
        
        return {"message": "Knowledge base update started in background"}
        
    except Exception as e:
        logger.error(f"Error starting knowledge base update: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))