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
    .example-prompt {
        background-color: #f9fafb;
        border: 1px solid #e5e7eb;
        border-radius: 0.5rem;
        padding: 0.75rem 1rem;
        margin: 0.5rem 0;
        cursor: pointer;
        transition: all 0.2s;
    }
    .example-prompt:hover {
        background-color: #f3f4f6;
        border-color: #2563eb;
        transform: translateX(5px);
    }
    .faq-item {
        background-color: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .faq-question {
        font-weight: 600;
        color: #1f2937;
        margin-bottom: 0.5rem;
    }
    .faq-answer {
        color: #6b7280;
        line-height: 1.6;
    }
    .destination-card {
        background: white;
        border-radius: 0.75rem;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        transition: transform 0.2s;
        margin-bottom: 1rem;
    }
    .destination-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .destination-image {
        width: 100%;
        height: 200px;
        object-fit: cover;
    }
    .destination-content {
        padding: 1rem;
    }
    .badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 1rem;
        font-size: 0.875rem;
        font-weight: 500;
        margin-right: 0.5rem;
    }
    .badge-trekking {
        background-color: #dbeafe;
        color: #1e40af;
    }
    .badge-cultural {
        background-color: #fef3c7;
        color: #92400e;
    }
    .badge-adventure {
        background-color: #dcfce7;
        color: #166534;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    .loading-dots {
        animation: pulse 1.5s ease-in-out infinite;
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
        if "chat_history" not in self.session_state:
            self.session_state.chat_history = []
        if "show_welcome" not in self.session_state:
            self.session_state.show_welcome = True
        
        # Example prompts for quick start
        self.example_prompts = [
            "🏔️ Plan a 10-day trek to Everest Base Camp",
            "🏛️ Show me cultural sites in Kathmandu Valley",
            "🎒 Budget-friendly 7-day Nepal itinerary",
            "🌄 Best time to visit Annapurna Circuit",
            "🐘 Wildlife safari in Chitwan National Park",
            "🧘 Spiritual retreats and meditation centers"
        ]
        
        # Popular destinations with images
        self.destinations = {
            "Everest Base Camp": {
                "image": "https://images.unsplash.com/photo-1544735716-392fe2489ffa?w=800",
                "type": "Trekking",
                "duration": "12-14 days",
                "difficulty": "Challenging"
            },
            "Annapurna Circuit": {
                "image": "https://images.unsplash.com/photo-1605540436563-5bca919ae766?w=800",
                "type": "Trekking",
                "duration": "15-20 days",
                "difficulty": "Moderate to Challenging"
            },
            "Kathmandu Valley": {
                "image": "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?w=800",
                "type": "Cultural",
                "duration": "3-5 days",
                "difficulty": "Easy"
            },
            "Pokhara": {
                "image": "https://images.unsplash.com/photo-1605640840605-14ac1855827b?w=800",
                "type": "Adventure",
                "duration": "3-4 days",
                "difficulty": "Easy to Moderate"
            },
            "Chitwan National Park": {
                "image": "https://images.unsplash.com/photo-1564760055775-d63b17a55c44?w=800",
                "type": "Wildlife",
                "duration": "2-3 days",
                "difficulty": "Easy"
            },
            "Lumbini": {
                "image": "https://images.unsplash.com/photo-1548013146-72479768bada?w=800",
                "type": "Spiritual",
                "duration": "1-2 days",
                "difficulty": "Easy"
            }
        }
    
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
            
            # Chat History Section
            if len(self.session_state.chat_history) > 0:
                with st.expander("💬 Chat History", expanded=False):
                    st.markdown(f"**{len(self.session_state.chat_history)} conversations**")
                    
                    for idx, chat in enumerate(reversed(self.session_state.chat_history[-5:])):
                        timestamp = datetime.fromisoformat(chat["timestamp"]).strftime("%H:%M")
                        user_preview = chat["user"][:40] + "..." if len(chat["user"]) > 40 else chat["user"]
                        st.markdown(f"**{timestamp}** - {user_preview}")
                    
                    if st.button("📥 Export History"):
                        self.export_chat_history()
            
            st.markdown("---")
            
            # Quick tools
            st.markdown("## 🛠️ Quick Tools")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📋 New Chat"):
                    self.session_state.messages = []
                    self.session_state.show_welcome = True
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
    
    def render_chat_history(self):
        """Render the chat history interface"""
        st.markdown('<h1 class="main-header">🏔️ Nepal Tourism RAG Guide</h1>', unsafe_allow_html=True)
        st.markdown('<p class="sub-header">Your intelligent virtual travel companion for exploring Nepal</p>', unsafe_allow_html=True)
        
        # Show welcome message and example prompts if no messages
        if len(self.session_state.messages) == 0 and self.session_state.show_welcome:
            self.render_welcome_section()
        
        # Display conversation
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
    
    def render_welcome_section(self):
        """Render welcome section with example prompts"""
        st.markdown("### 👋 Welcome! How can I help you explore Nepal?")
        
        st.markdown("#### 💡 Try these example questions:")
        
        # Create columns for example prompts
        col1, col2 = st.columns(2)
        
        for idx, prompt in enumerate(self.example_prompts):
            col = col1 if idx % 2 == 0 else col2
            with col:
                if st.button(prompt, key=f"example_{idx}", use_container_width=True):
                    # Remove emoji and use as prompt
                    clean_prompt = prompt.split(" ", 1)[1]
                    self.handle_example_prompt(clean_prompt)
        
        st.markdown("---")
        
        # Popular destinations preview
        st.markdown("### 🌟 Popular Destinations")
        self.render_destination_cards()

    def handle_chat_input(self):
        """Handle chat input and interactions"""
        if prompt := st.chat_input("Ask about Nepal travel, itineraries, or recommendations..."):
            # Hide welcome section after first message
            self.session_state.show_welcome = False
            
            # Add user message
            self.session_state.messages.append({"role": "user", "content": prompt})
            
            # Show loading animation
            with st.chat_message("assistant"):
                with st.spinner("🔍 Searching knowledge base..."):
                    response = self.get_chat_response(prompt)
                
                # Add assistant message to history
                self.session_state.messages.append(response)
                
                # Store in chat history for persistence
                self.session_state.chat_history.append({
                    "timestamp": datetime.now().isoformat(),
                    "user": prompt,
                    "assistant": response["content"]
                })
            
            # Rerun to update the display
            st.rerun()
    
    def handle_example_prompt(self, prompt: str):
        """Handle example prompt click"""
        self.session_state.show_welcome = False
        self.session_state.messages.append({"role": "user", "content": prompt})
        
        # Get response
        response = self.get_chat_response(prompt)
        self.session_state.messages.append(response)
        
        # Store in history
        self.session_state.chat_history.append({
            "timestamp": datetime.now().isoformat(),
            "user": prompt,
            "assistant": response["content"]
        })
        
        st.rerun()
    
    def render_destination_cards(self):
        """Render destination cards with images"""
        cols = st.columns(3)
        
        for idx, (name, info) in enumerate(list(self.destinations.items())[:6]):
            with cols[idx % 3]:
                try:
                    st.image(info["image"], use_container_width=True)
                except:
                    # Fallback if image fails to load
                    st.markdown(f"### {name}")
                
                st.markdown(f"**{name}**")
                st.markdown(f"🎯 {info['type']} • ⏱️ {info['duration']}")
                st.markdown(f"💪 {info['difficulty']}")
                
                if st.button(f"Learn More", key=f"dest_{idx}", use_container_width=True):
                    self.handle_example_prompt(f"Tell me about {name}")
    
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
                
                # Transform API response to frontend message format
                return {
                    "role": "assistant",
                    "content": data.get("response", ""),
                    "metadata": {
                        "sources": data.get("sources", []),
                        "suggestions": data.get("suggestions", []),
                        **data.get("metadata", {})
                    }
                }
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
        if not packing_list or len(packing_list) == 0:
            st.info("No packing list available for this itinerary.")
            return
        
        # Ensure we have a valid number of columns (between 1 and 4)
        num_cols = min(max(len(packing_list), 1), 4)
        cols = st.columns(num_cols)
        
        for idx, (category, items) in enumerate(packing_list.items()):
            with cols[idx % num_cols]:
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
        st.success("PDF export feature coming soon! For now, you can copy the itinerary text.")
        # Implementation would use ReportLab or similar library
    
    def share_itinerary(self):
        """Share itinerary functionality"""
        if self.session_state.itinerary:
            itinerary_text = f"Check out my Nepal itinerary: {self.session_state.itinerary.get('title', 'Nepal Trip')}"
            st.info(f"Share this: {itinerary_text}")
            st.code(itinerary_text, language=None)
    
    def export_chat_history(self):
        """Export chat history as text file"""
        if not self.session_state.chat_history:
            st.warning("No chat history to export")
            return
        
        # Create text content
        content = "Nepal Tourism RAG Guide - Chat History\n"
        content += "=" * 50 + "\n\n"
        
        for chat in self.session_state.chat_history:
            timestamp = datetime.fromisoformat(chat["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
            content += f"[{timestamp}]\n"
            content += f"You: {chat['user']}\n"
            content += f"Assistant: {chat['assistant']}\n"
            content += "-" * 50 + "\n\n"
        
        # Provide download
        st.download_button(
            label="📥 Download Chat History",
            data=content,
            file_name=f"nepal_chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain"
        )
    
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
            self.render_chat_history()
        
        with tab2:
            self.render_itinerary_builder()
        
        with tab3:
            self.render_resources_tab()
        
        with tab4:
            self.render_about_tab()
            
        # Handle chat input (globally available at bottom)
        self.handle_chat_input()
    
    def render_resources_tab(self):
        """Render resources tab"""
        st.markdown("## 📚 Nepal Travel Resources")
        
        # FAQ Section
        st.markdown("### ❓ Frequently Asked Questions")
        self.render_faq_section()
        
        st.markdown("---")
        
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
    
    def render_faq_section(self):
        """Render FAQ section with common questions"""
        faqs = [
            {
                "question": "Do I need a visa to visit Nepal?",
                "answer": "Most nationalities can obtain a visa on arrival at Tribhuvan International Airport or at land border crossings. You can also apply online through the Nepal Immigration website. Tourist visas are available for 15, 30, or 90 days."
            },
            {
                "question": "What's the best time to visit Nepal?",
                "answer": "The best times are Spring (March-May) and Autumn (September-November) for trekking and clear mountain views. Winter (December-February) is good for lower altitude areas and wildlife safaris. Monsoon season (June-August) brings rain but lush landscapes."
            },
            {
                "question": "How much does a trip to Nepal cost?",
                "answer": "Budget travelers can manage on $25-40/day, mid-range travelers $50-100/day, and luxury travelers $150+/day. Trekking costs vary: teahouse treks $25-40/day, organized treks $50-100/day. Everest Base Camp trek typically costs $1,200-2,500 total."
            },
            {
                "question": "Do I need travel insurance?",
                "answer": "Yes, highly recommended! Ensure your policy covers trekking up to the altitude you plan to reach (5,500m+ for EBC), helicopter evacuation, and medical expenses. Many policies exclude trekking above certain altitudes."
            },
            {
                "question": "Is Nepal safe for solo travelers?",
                "answer": "Yes, Nepal is generally safe for solo travelers, including women. The Nepali people are known for their hospitality. However, take normal precautions: avoid walking alone at night, keep valuables secure, and stay on established trekking routes."
            },
            {
                "question": "What permits do I need for trekking?",
                "answer": "Most treks require TIMS (Trekkers' Information Management System) card and National Park/Conservation Area permits. Popular areas like Annapurna and Everest require specific permits. Your trekking agency can arrange these, or get them in Kathmandu/Pokhara."
            },
            {
                "question": "Can I trek independently or do I need a guide?",
                "answer": "As of 2023, solo trekking is restricted in many areas. You need either a licensed guide or trek with at least one other person. Popular routes like Annapurna Circuit and Everest Base Camp require guides. Hiring a guide enhances safety and supports local communities."
            },
            {
                "question": "What's the altitude sickness risk?",
                "answer": "Altitude sickness (AMS) is a real concern above 2,500m. Symptoms include headache, nausea, and fatigue. Prevention: ascend slowly, stay hydrated, avoid alcohol, and acclimatize properly. Descend immediately if symptoms worsen. Consider Diamox after consulting a doctor."
            },
            {
                "question": "What currency is used and can I use cards?",
                "answer": "Nepali Rupee (NPR) is the currency. ATMs are available in major cities but rare in trekking areas. Carry enough cash for treks. Credit cards accepted in upscale hotels/restaurants in cities, but cash is king elsewhere. USD and EUR can be exchanged easily."
            },
            {
                "question": "What vaccinations do I need?",
                "answer": "Recommended: Hepatitis A & B, Typhoid, Tetanus, and Rabies (if trekking). Japanese Encephalitis for Terai region visits. Consult a travel clinic 6-8 weeks before departure. Malaria prophylaxis may be needed for lowland areas."
            }
        ]
        
        for idx, faq in enumerate(faqs):
            with st.expander(f"❓ {faq['question']}", expanded=False):
                st.markdown(faq['answer'])
                
                # Add "Ask more" button
                if st.button(f"💬 Ask more about this", key=f"faq_{idx}"):
                    self.handle_example_prompt(faq['question'])
    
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