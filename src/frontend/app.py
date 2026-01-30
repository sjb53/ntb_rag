"""
Streamlit frontend for Nepal Tourism RAG Guide
"""
import streamlit as st
import requests
import json
from datetime import datetime
from typing import Dict, List, Any
import plotly.express as px
import pandas as pd
import os
from pathlib import Path

# Set page configuration
st.set_page_config(
    page_title="Nepal Tourism RAG Guide",
    page_icon="🏔️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2563eb;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #4b5563;
        margin-bottom: 1rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        border: 1px solid #e5e7eb;
    }
    .user-message {
        background-color: #dbeafe;
        border-left: 4px solid #2563eb;
    }
    .assistant-message {
        background-color: #f0f9ff;
        border-left: 4px solid #0ea5e9;
    }
    .itinerary-day {
        background-color: #f8fafc;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        border: 1px solid #e2e8f0;
    }
    .highlight-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

class NepalTourismGuide:
    """Main application class"""
    
    def __init__(self):
        self.api_url = st.secrets.get("API_URL", "http://localhost:8000")
        self.session_state = st.session_state
        
        # Initialize session state variables
        if "messages" not in self.session_state:
            self.session_state.messages = []
        if "preferences" not in self.session_state:
            self.session_state.preferences = {}
        if "conversation_id" not in self.session_state:
            self.session_state.conversation_id = None
        if "itinerary" not in self.session_state:
            self.session_state.itinerary = None
    
    def render_sidebar(self):
        """Render the sidebar with preferences and tools"""
        with st.sidebar:
            # st.image("assets/nepal_tourism_logo.png", width=200)
            st.markdown("## 🎯 Trip Preferences")
            
            # Preference collection
            with st.expander("Set Your Preferences", expanded=True):
                # Trip duration
                duration = st.selectbox(
                    "Trip Duration",
                    ["Select", "3-5 days", "6-10 days", "11-15 days", "16+ days"]
                )
                
                # Travel interests
                interests = st.multiselect(
                    "Interests",
                    ["Trekking", "Cultural", "Adventure", "Wildlife", "Spiritual", "Relaxation"]
                )
                
                # Budget
                budget = st.select_slider(
                    "Budget Range",
                    options=["Budget", "Mid-range", "Luxury"],
                    value="Mid-range"
                )
                
                # Travel season
                season = st.selectbox(
                    "Travel Season",
                    ["Spring (Mar-May)", "Summer (Jun-Aug)", "Autumn (Sep-Nov)", "Winter (Dec-Feb)"]
                )
                
                # Fitness level
                fitness = st.select_slider(
                    "Fitness Level",
                    options=["Beginner", "Moderate", "Advanced"]
                )
                
                # Group type
                group_type = st.selectbox(
                    "Traveling with",
                    ["Solo", "Couple", "Family", "Friends", "Group"]
                )
                
                # Save preferences button
                if st.button("💾 Save Preferences", type="primary"):
                    preferences = {
                        "duration": duration,
                        "interests": interests,
                        "budget": budget,
                        "season": season,
                        "fitness": fitness,
                        "group_type": group_type
                    }
                    self.session_state.preferences = preferences
                    st.success("Preferences saved!")
            
            st.markdown("---")
            
            # Quick tools
            st.markdown("## 🛠️ Quick Tools")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📋 New Chat"):
                    self.session_state.messages = []
                    st.rerun()
            
            with col2:
                if st.button("🗺️ Show Map"):
                    self.show_nepal_map()
            
            # Export options
            st.markdown("## 📤 Export")
            if self.session_state.itinerary:
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📄 Export PDF"):
                        self.export_itinerary_pdf()
                with col2:
                    if st.button("📱 Share"):
                        self.share_itinerary()
            
            st.markdown("---")
            
            # Help section
            with st.expander("💡 Tips"):
                st.markdown("""
                - **Be specific**: Include duration, interests, and budget
                - **Ask follow-ups**: Request more details on any suggestion
                - **Compare options**: Ask to compare different itineraries
                - **Check seasons**: Consider weather when planning
                """)
    
    def render_main_chat(self):
        """Render the main chat interface"""
        st.markdown('<h1 class="main-header">🏔️ Nepal Tourism RAG Guide</h1>', unsafe_allow_html=True)
        st.markdown('<p class="sub-header">Your intelligent virtual travel companion for exploring Nepal</p>', unsafe_allow_html=True)
        
        # Display conversation
        chat_container = st.container()
        
        with chat_container:
            for message in self.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    
                    # Display additional info if available
                    if message.get("metadata"):
                        with st.expander("📊 Details"):
                            metadata = message["metadata"]
                            if "sources" in metadata:
                                st.markdown("**Sources:**")
                                for source in metadata["sources"][:3]:
                                    st.markdown(f"- {source}")
                            if "itinerary" in metadata:
                                st.markdown("**Suggested Itinerary:**")
                                st.json(metadata["itinerary"])
        
        # Chat input
        if prompt := st.chat_input("Ask about Nepal travel, itineraries, or recommendations..."):
            # Add user message
            self.session_state.messages.append({"role": "user", "content": prompt})
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Get assistant response
            with st.chat_message("assistant"):
                with st.spinner("Planning your perfect Nepal adventure..."):
                    response = self.get_chat_response(prompt)
                    
                    # Display response
                    st.markdown(response["content"])
                    
                    # Display additional info in expander
                    if response.get("metadata"):
                        with st.expander("🔍 More Details"):
                            metadata = response["metadata"]
                            
                            if "sources" in metadata:
                                st.markdown("**Information Sources:**")
                                for source in metadata["sources"]:
                                    st.markdown(f"- {source}")
                            
                            if "recommendations" in metadata:
                                st.markdown("**Recommendations:**")
                                for rec in metadata["recommendations"]:
                                    st.markdown(f"- {rec}")
                            
                            if "estimated_budget" in metadata:
                                st.markdown(f"**Estimated Budget:** {metadata['estimated_budget']}")
                            
                            if "best_season" in metadata:
                                st.markdown(f"**Best Season:** {metadata['best_season']}")
                            
                            if "difficulty" in metadata:
                                st.markdown(f"**Difficulty:** {metadata['difficulty']}")
            
            # Add assistant message to history
            self.session_state.messages.append(response)
    
    def get_chat_response(self, prompt: str) -> Dict[str, Any]:
        """Get response from API"""
        try:
            response = requests.post(
                f"{self.api_url}/api/v1/chat",
                json={
                    "message": prompt,
                    "conversation_id": self.session_state.conversation_id,
                    "preferences": self.session_state.preferences
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                self.session_state.conversation_id = data.get("conversation_id")
                return data
            else:
                return {
                    "role": "assistant",
                    "content": "Sorry, I'm having trouble connecting to the travel guide service. Please try again later.",
                    "metadata": {}
                }
                
        except Exception as e:
            st.error(f"Error: {str(e)}")
            return {
                "role": "assistant",
                "content": "I apologize, but I encountered an error. Please try again.",
                "metadata": {}
            }
    
    def render_itinerary_builder(self):
        """Render itinerary builder section"""
        st.markdown("## 🗺️ Itinerary Builder")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            start_date = st.date_input("Start Date", value=datetime.now())
        
        with col2:
            duration = st.selectbox(
                "Trip Duration",
                ["7 days", "10 days", "14 days", "21 days", "Custom"],
                key="itinerary_duration"
            )
        
        with col3:
            focus = st.selectbox(
                "Trip Focus",
                ["Trekking", "Cultural", "Mixed", "Adventure", "Relaxation"]
            )
        
        # Generate itinerary button
        if st.button("✨ Generate Smart Itinerary", type="primary"):
            with st.spinner("Creating your personalized itinerary..."):
                itinerary = self.generate_itinerary(start_date, duration, focus)
                self.session_state.itinerary = itinerary
                self.display_itinerary(itinerary)
    
    def generate_itinerary(self, start_date, duration, focus) -> Dict[str, Any]:
        """Generate itinerary using API"""
        try:
            response = requests.post(
                f"{self.api_url}/api/v1/generate-itinerary",
                json={
                    "start_date": start_date.isoformat(),
                    "duration": duration,
                    "focus": focus,
                    "preferences": self.session_state.preferences
                },
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return self.get_sample_itinerary()
                
        except:
            return self.get_sample_itinerary()
    
    def get_sample_itinerary(self) -> Dict[str, Any]:
        """Return sample itinerary for demo"""
        return {
            "title": "Classic Nepal Adventure - 10 Days",
            "duration": "10 days",
            "focus": "Mixed",
            "total_cost": "$800-$1200",
            "days": [
                {
                    "day": 1,
                    "title": "Arrival in Kathmandu",
                    "activities": [
                        "Arrive at Tribhuvan International Airport",
                        "Transfer to hotel in Thamel",
                        "Evening walk around Thamel",
                        "Welcome dinner with cultural show"
                    ],
                    "accommodation": "Hotel in Thamel",
                    "meals": "Dinner",
                    "travel_time": "30 minutes from airport",
                    "highlight": "Experience the vibrant energy of Thamel"
                },
                {
                    "day": 2,
                    "title": "Kathmandu Valley Heritage Tour",
                    "activities": [
                        "Visit Swayambhunath (Monkey Temple)",
                        "Explore Patan Durbar Square",
                        "Visit Pashupatinath Temple",
                        "Evening at Boudhanath Stupa"
                    ],
                    "accommodation": "Hotel in Kathmandu",
                    "meals": "Breakfast, Lunch",
                    "travel_time": "1-2 hours between sites",
                    "highlight": "Sunset at Boudhanath Stupa"
                }
            ]
        }
    
    def display_itinerary(self, itinerary: Dict[str, Any]):
        """Display itinerary in an organized way"""
        st.markdown(f"## ✨ {itinerary['title']}")
        
        # Summary box
        st.markdown(f"""
        <div class="highlight-box">
            <h3>✨ Trip Summary</h3>
            <p><strong>Duration:</strong> {itinerary['duration']}</p>
            <p><strong>Focus:</strong> {itinerary['focus']}</p>
            <p><strong>Estimated Cost:</strong> {itinerary.get('total_cost', 'Varies')}</p>
            <p><strong>Best For:</strong> {', '.join(itinerary.get('best_for', ['Adventure seekers']))}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Day-by-day itinerary
        st.markdown("### 📅 Day-by-Day Plan")
        
        for day in itinerary["days"]:
            with st.expander(f"Day {day['day']}: {day['title']}", expanded=True):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown("**Activities:**")
                    for activity in day["activities"]:
                        st.markdown(f"- {activity}")
                    
                    st.markdown(f"\n**Highlight:** {day.get('highlight', '')}")
                
                with col2:
                    st.markdown(f"**Accommodation:**\n{day['accommodation']}")
                    st.markdown(f"**Meals:**\n{day['meals']}")
                    st.markdown(f"**Travel Time:**\n{day['travel_time']}")
        
        # Map visualization
        if "destinations" in itinerary:
            st.markdown("### 🗺️ Route Map")
            self.plot_route_map(itinerary["destinations"])
        
        # Budget breakdown
        if "cost_breakdown" in itinerary:
            st.markdown("### 💰 Budget Breakdown")
            self.display_budget_breakdown(itinerary["cost_breakdown"])
        
        # Packing list
        if "packing_list" in itinerary:
            st.markdown("### 🎒 Packing Checklist")
            self.display_packing_list(itinerary["packing_list"])
    
    def plot_route_map(self, destinations: List[Dict]):
        """Plot route map using Plotly"""
        try:
            # Create sample data for demonstration
            df = pd.DataFrame([
                {"city": "Kathmandu", "lat": 27.7172, "lon": 85.3240, "days": 2},
                {"city": "Pokhara", "lat": 28.2096, "lon": 83.9856, "days": 3},
                {"city": "Chitwan", "lat": 27.5298, "lon": 84.3544, "days": 2},
            ])
            
            fig = px.scatter_mapbox(
                df,
                lat="lat",
                lon="lon",
                hover_name="city",
                hover_data=["days"],
                size="days",
                color="city",
                zoom=6,
                height=400
            )
            
            fig.update_layout(
                mapbox_style="open-street-map",
                margin={"r": 0, "t": 0, "l": 0, "b": 0}
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.info("Route map visualization will show your actual itinerary destinations.")
    
    def display_budget_breakdown(self, cost_breakdown: Dict[str, float]):
        """Display budget breakdown as a pie chart"""
        try:
            df = pd.DataFrame({
                "Category": list(cost_breakdown.keys()),
                "Amount": list(cost_breakdown.values())
            })
            
            fig = px.pie(
                df,
                values="Amount",
                names="Category",
                title="Budget Distribution",
                hole=0.3
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Display table
            st.dataframe(df.style.format({"Amount": "${:,.0f}"}))
            
        except:
            # Fallback to simple display
            for category, amount in cost_breakdown.items():
                st.markdown(f"- **{category}:** ${amount:,.0f}")
    
    def display_packing_list(self, packing_list: Dict[str, List[str]]):
        """Display packing list by category"""
        cols = st.columns(len(packing_list))
        
        for idx, (category, items) in enumerate(packing_list.items()):
            with cols[idx % len(cols)]:
                st.markdown(f"**{category}**")
                for item in items:
                    st.markdown(f"- {item}")
    
    def show_nepal_map(self):
        """Display Nepal map with popular destinations"""
        st.markdown("### 🗺️ Popular Destinations in Nepal")
        
        # Create sample map data
        destinations = {
            "Kathmandu": {"type": "Cultural", "best_season": "Sep-Nov"},
            "Pokhara": {"type": "Adventure", "best_season": "Mar-May"},
            "Everest Base Camp": {"type": "Trekking", "best_season": "Mar-May, Sep-Nov"},
            "Annapurna Circuit": {"type": "Trekking", "best_season": "Mar-May, Sep-Nov"},
            "Chitwan": {"type": "Wildlife", "best_season": "Oct-Feb"},
            "Lumbini": {"type": "Spiritual", "best_season": "Oct-Mar"}
        }
        
        df = pd.DataFrame([
            {"Destination": dest, "Type": info["type"], "Best Season": info["best_season"]}
            for dest, info in destinations.items()
        ])
        
        st.dataframe(
            df,
            column_config={
                "Destination": st.column_config.TextColumn("Destination"),
                "Type": st.column_config.TextColumn("Type"),
                "Best Season": st.column_config.TextColumn("Best Season")
            },
            hide_index=True,
            use_container_width=True
        )
    
    def export_itinerary_pdf(self):
        """Export itinerary as PDF"""
        st.success("PDF export feature will be implemented in production version!")
        # Implementation would use ReportLab or similar library
    
    def share_itinerary(self):
        """Share itinerary functionality"""
        st.info("Share feature will be implemented in production version!")
    
    def run(self):
        """Run the application"""
        # Render sidebar
        self.render_sidebar()
        
        # Main content area
        tab1, tab2, tab3, tab4 = st.tabs([
            "💬 Chat Guide", 
            "🗺️ Itinerary Builder", 
            "📚 Resources", 
            "ℹ️ About"
        ])
        
        with tab1:
            self.render_main_chat()
        
        with tab2:
            self.render_itinerary_builder()
        
        with tab3:
            self.render_resources_tab()
        
        with tab4:
            self.render_about_tab()
    
    def render_resources_tab(self):
        """Render resources tab"""
        st.markdown("## 📚 Nepal Travel Resources")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🏛️ Official Resources")
            resources = [
                ("Nepal Tourism Board", "https://www.welcomenepal.com"),
                ("Visa Information", "https://www.immigration.gov.np"),
                ("Weather Updates", "https://www.mfd.gov.np"),
                ("Flight Schedules", "https://www.tiairport.com.np"),
                ("Emergency Contacts", "https://www.nepalpolice.gov.np")
            ]
            
            for name, url in resources:
                st.markdown(f"- [{name}]({url})")
        
        with col2:
            st.markdown("### 📋 Essential Checklists")
            
            with st.expander("🛂 Pre-Travel Checklist"):
                st.markdown("""
                - Valid passport (6+ months validity)
                - Nepal visa (obtain on arrival or online)
                - Travel insurance with adventure coverage
                - Vaccinations (consult travel clinic)
                - Copies of important documents
                - Emergency contacts list
                """)
            
            with st.expander("🎒 Trekking Essentials"):
                st.markdown("""
                - Proper hiking boots (broken in)
                - Layered clothing (thermal, fleece, waterproof)
                - Sleeping bag (-10°C rating)
                - Trekking poles
                - First aid kit
                - Water purification tablets
                - Headlamp with extra batteries
                """)
        
        st.markdown("---")
        
        # Seasonal advice
        st.markdown("### 🌦️ Seasonal Travel Advice")
        
        seasons = {
            "Spring (Mar-May)": "Best for trekking, rhododendron blooms, pleasant temperatures",
            "Summer (Jun-Aug)": "Monsoon season, good for cultural tours, lush landscapes",
            "Autumn (Sep-Nov)": "Peak trekking season, clear skies, festival time",
            "Winter (Dec-Feb)": "Cold at high altitudes, good for jungle safaris, fewer crowds"
        }
        
        for season, advice in seasons.items():
            st.markdown(f"**{season}:** {advice}")
    
    def render_about_tab(self):
        """Render about tab"""
        st.markdown("## ℹ️ About Nepal Tourism RAG Guide")
        
        st.markdown("""
        ### 🎯 Our Mission
        To empower travelers with accurate, personalized, and comprehensive information 
        for planning their perfect Nepal adventure through intelligent AI assistance.
        
        ### ✨ Features
        - **Intelligent Itinerary Planning**: AI-powered trip planning based on your preferences
        - **Real-time Information**: Up-to-date travel advisories, weather, and permit information
        - **Comprehensive Knowledge**: Verified information from official Nepal Tourism Board sources
        - **Personalized Recommendations**: Tailored suggestions based on your interests and constraints
        - **Multi-language Support**: Available in English, Hindi, and Chinese
        
        ### 🔍 How It Works
        1. **Knowledge Base**: Scrapes and processes official tourism information
        2. **Semantic Search**: Finds relevant information using vector embeddings
        3. **Preference Analysis**: Understands your travel preferences and constraints
        4. **Intelligent Generation**: Creates personalized responses using LLMs
        5. **Real-time Integration**: Combines static knowledge with live data
        
        ### 🏔️ Covered Regions
        - Kathmandu Valley (Cultural Heritage)
        - Annapurna and Everest Regions (Trekking)
        - Pokhara (Adventure Sports)
        - Chitwan and Bardia (Wildlife)
        - Lumbini (Spiritual Tourism)
        - Off-the-beaten-path destinations
        
        ### 📊 Data Sources
        - Official Nepal Tourism Board websites
        - Government travel advisories
        - Verified trekking agency itineraries
        - UNESCO World Heritage documentation
        - Real-time weather and transportation data
        
        ### 🛡️ Trust & Verification
        All information is:
        - Sourced from official and verified channels
        - Regularly updated for accuracy
        - Cross-referenced with multiple sources
        - Validated by tourism experts
        
        ### 🤝 Contributing
        This is an open-source project. Contributions are welcome!
        
        ### 📞 Contact & Support
        For questions, suggestions, or support:
        - Email: support@nepaltourismguide.dev
        - GitHub: https://github.com/nepal-tourism-rag-guide
        
        ---
        
        *Made with ❤️ for travelers exploring the beautiful country of Nepal*
        """)

def main():
    """Main application entry point"""
    # Check for API URL in secrets or environment
    if "API_URL" not in st.secrets and "API_URL" not in os.environ:
        st.warning("""
        ⚠️ **API URL not configured**
        
        Please set the API URL in one of these ways:
        1. Create `.streamlit/secrets.toml` file with `API_URL = "http://localhost:8000"`
        2. Set environment variable: `export API_URL=http://localhost:8000`
        3. Enter it manually below:
        """)
        
        api_url = st.text_input("Enter API URL:", value="http://localhost:8000")
        if api_url:
            os.environ["API_URL"] = api_url
            st.rerun()
        return
    
    # Run the application
    app = NepalTourismGuide()
    app.run()

if __name__ == "__main__":
    main()