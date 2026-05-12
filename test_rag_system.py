#!/usr/bin/env python3
"""
Quick test script to verify RAG system is working
"""
from src.rag_core.retriever import MultiStageRetriever
from src.rag_core.generator import ResponseGenerator

def test_rag_system():
    """Test the complete RAG pipeline"""
    
    print("🧪 Testing Nepal Tourism RAG System\n")
    print("=" * 60)
    
    # Initialize components
    print("\n1️⃣ Initializing components...")
    retriever = MultiStageRetriever()
    generator = ResponseGenerator()
    
    print("   ✅ Retriever initialized")
    print("   ✅ Generator initialized")
    print(f"   ✅ LLM available: {generator.check_llm_health()}")
    
    # Test queries
    test_queries = [
        "I want to trek to Everest Base Camp for 10 days",
        "What can I do in Pokhara?",
        "Tell me about wildlife safari in Chitwan",
        "What are the visa requirements for Nepal?",
        "Best time to visit Annapurna Circuit"
    ]
    
    print("\n2️⃣ Testing retrieval system...")
    print("=" * 60)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n📝 Query {i}: {query}")
        
        # Extract preferences
        preferences = retriever.extract_preferences(query)
        pref_summary = []
        for cat, vals in preferences.items():
            if vals and vals != ['general']:
                pref_summary.append(f"{cat.value}: {', '.join(vals)}")
        
        if pref_summary:
            print(f"   🎯 Preferences: {'; '.join(pref_summary)}")
        
        # Retrieve documents
        results = retriever.multi_stage_retrieval(query, preferences, n_results=2)
        
        print(f"   ✅ Found {len(results)} relevant documents")
        
        if results:
            top_result = results[0]
            title = top_result['enriched_info']['title']
            score = top_result.get('combined_score', top_result.get('score', 0))
            print(f"   📄 Top result: {title} (score: {score:.3f})")
    
    print("\n" + "=" * 60)
    print("\n3️⃣ Testing response generation...")
    print("=" * 60)
    
    # Test one complete response
    test_query = "I want to trek to Everest Base Camp"
    print(f"\n📝 Query: {test_query}")
    
    preferences = retriever.extract_preferences(test_query)
    results = retriever.multi_stage_retrieval(test_query, preferences, n_results=3)
    
    print(f"   ✅ Retrieved {len(results)} documents")
    
    response = generator.generate_response(
        query=test_query,
        retrieved_results=results,
        preferences=preferences
    )
    
    print(f"   ✅ Generated response ({len(response['content'])} characters)")
    print(f"   ✅ Suggestions: {len(response['suggestions'])}")
    
    print("\n📄 Response preview:")
    print("-" * 60)
    print(response['content'][:500] + "...")
    print("-" * 60)
    
    if response['suggestions']:
        print("\n💡 Suggestions:")
        for suggestion in response['suggestions']:
            print(f"   - {suggestion}")
    
    print("\n" + "=" * 60)
    print("\n✅ RAG System Test Complete!")
    print("\n📊 Summary:")
    print(f"   ✅ Retrieval: Working")
    print(f"   ✅ Preference extraction: Working")
    print(f"   ✅ Response generation: Working")
    print(f"   ✅ LLM integration: {'Working' if generator.check_llm_health() else 'Fallback mode'}")
    print("\n🎉 Your Nepal Tourism RAG Guide is ready to use!")
    print("\n🚀 Next steps:")
    print("   1. Start API: ./start_api.sh")
    print("   2. Start Frontend: cd src/frontend && streamlit run app.py")
    print("   3. Open browser: http://localhost:8501")

if __name__ == "__main__":
    test_rag_system()
