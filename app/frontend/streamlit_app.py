import streamlit as st
import requests
import json
import asyncio
from datetime import datetime, timedelta
import pandas as pd
import plotly.express as px
from typing import Dict, List, Any
import os
import logging
from dotenv import load_dotenv, dotenv_values



# Set up logger
logger = logging.getLogger("streamlit_app")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

load_dotenv()

# logger.info("Environment variables loaded.")
# logger.info(f"{dotenv_values()}")   

# Configure the page
st.set_page_config(
    page_title="Restaurant Agent AI",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid;
    }
    .user-message {
        background-color: #e3f2fd;
        border-left-color: #2196f3;
    }
    .agent-message {
        background-color: #f3e5f5;
        border-left-color: #9c27b0;
    }
    .suggestion-button {
        margin: 0.25rem;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        border: 1px solid #ddd;
        background-color: white;
        cursor: pointer;
        transition: all 0.3s;
    }
    .suggestion-button:hover {
        background-color: #f0f0f0;
        border-color: #1f77b4;
    }
    .reservation-card {
        border: 1px solid #ddd;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: white;
    }
    .menu-item {
        border-bottom: 1px solid #eee;
        padding: 0.5rem 0;
    }
    .rating-stars {
        color: #ffd700;
        font-size: 1.2rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'current_context' not in st.session_state:
    st.session_state.current_context = {}

if 'processing_input' not in st.session_state:
    st.session_state.processing_input = False

if 'last_input' not in st.session_state:
    st.session_state.last_input = None

if 'last_input_time' not in st.session_state:
    st.session_state.last_input_time = None

if 'clear_input' not in st.session_state:
    st.session_state.clear_input = False

# API configuration
API_BASE_URL = "http://localhost:8000"

def call_api(endpoint: str, method: str = "GET", data: Dict = None) -> Dict:
    """Make API calls to the backend"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        
        if method == "GET":
            response = requests.get(url, params=data)
        elif method == "POST":
            response = requests.post(url, json=data)
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {str(e)}")
        return {}

def chat_with_agent(message: str) -> Dict:
    """Send message to the agent and get response"""
    try:
        data = {
            "message": message,
            "user_id": "demo_user",
            "context": st.session_state.current_context
        }
        
        response = call_api("/chat", method="POST", data=data)
        
        # Add some debugging
        if not response:
            st.warning("No response received from the agent. Please try again.")
            return {"response": "I'm having trouble processing your request. Please try again.", "suggestions": [], "data": None}
        
        return response
    except Exception as e:
        st.error(f"Error communicating with agent: {str(e)}")
        return {"response": "I encountered an error. Please try again.", "suggestions": [], "data": None}

def display_chat_message(message: str, is_user: bool = True):
    """Display a chat message with proper styling"""
    if is_user:
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>You:</strong> {message}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message agent-message">
            <strong>Agent:</strong> {message}
        </div>
        """, unsafe_allow_html=True)

def display_suggestions(suggestions: List[str]):
    """Display suggestion buttons"""
    if suggestions:
        st.write("**Quick Actions:**")
        cols = st.columns(len(suggestions))
        for i, suggestion in enumerate(suggestions):
            # Use a more unique key to prevent conflicts
            button_key = f"suggestion_{i}_{hash(suggestion)}"
            if cols[i].button(suggestion, key=button_key):
                return suggestion
    return None

def display_reservations(reservations: List[Dict]):
    """Display reservation results"""
    if not reservations:
        st.info("No reservations found for your criteria.")
        return
    
    st.subheader("Available Reservations")
    
    for reservation in reservations:
        with st.container():
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.markdown(f"""
                <div class="reservation-card">
                    <h4>{reservation['restaurant']}</h4>
                    <p><strong>Date:</strong> {reservation['date']} at {reservation['time']}</p>
                    <p><strong>Party Size:</strong> {reservation['party_size']} people</p>
                    <p><strong>Cuisine:</strong> {reservation['cuisine']}</p>
                    <p><strong>Location:</strong> {reservation['location']}</p>
                    <p><strong>Price Estimate:</strong> {reservation['price_estimate']}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.write(f"**Rating:** {reservation['rating']} ⭐")
                st.write(f"**Platform:** {reservation['platform'].title()}")
            
            with col3:
                if st.button(f"Book on {reservation['platform'].title()}", key=f"book_{reservation['restaurant']}_{reservation['time']}"):
                    # Handle booking
                    st.success(f"Booking initiated for {reservation['restaurant']}!")

def display_menu(menu_data: Dict):
    """Display restaurant menu"""
    if not menu_data:
        st.info("Menu not available.")
        return
    
    st.subheader(f"Menu - {menu_data.get('restaurant', 'Restaurant')}")
    
    # Check for error message
    if menu_data.get('error'):
        st.error(menu_data['error'])
        return
    
    # Display menu summary
    summary = menu_data.get('summary', {})
    if summary:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Items", summary.get('total_items', 0))
        with col2:
            st.metric("Price Range", summary.get('price_range', 'N/A'))
        with col3:
            st.metric("Categories", len(summary.get('categories', [])))
    
    # Display menu categories
    categories = menu_data.get('categories', {})
    if not categories:
        st.info("No menu items found.")
        return
        
    for category, items in categories.items():
        if items:  # Only show categories that have items
            st.write(f"**{category.title()}**")
            for item in items:
                with st.expander(f"{item['name']} - {item['price']}"):
                    st.write(f"**Description:** {item['description']}")
                    if item.get('dietary_info'):
                        st.write(f"**Dietary:** {', '.join(item['dietary_info'])}")
                    if item.get('allergens'):
                        st.write(f"**Allergens:** {', '.join(item['allergens'])}")

def display_restaurant_info(enriched_data: Dict):
    """Display enriched restaurant information"""
    if not enriched_data:
        st.info("Restaurant information not available.")
        return
    
    st.subheader("Restaurant Information")
    
    # Basic info
    basic_info = enriched_data.get('basic_info', {})
    if basic_info:
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Name:** {basic_info.get('name', 'N/A')}")
            st.write(f"**Cuisine:** {basic_info.get('cuisine', 'N/A')}")
            st.write(f"**Price Range:** {basic_info.get('price_range', 'N/A')}")
            st.write(f"**Address:** {basic_info.get('address', 'N/A')}")
        
        with col2:
            st.write(f"**Rating:** {basic_info.get('rating', 'N/A')} ⭐")
            st.write(f"**Phone:** {basic_info.get('phone', 'N/A')}")
            st.write(f"**Website:** {basic_info.get('website', 'N/A')}")
    
    # Reviews
    reviews = enriched_data.get('reviews', {})
    if reviews:
        st.write("**Reviews:**")
        for source, review_data in reviews.items():
            if isinstance(review_data, dict) and 'top_reviews' in review_data:
                st.write(f"**{source.title()}:** {review_data.get('rating', 'N/A')} ⭐ ({review_data.get('review_count', 0)} reviews)")
                for review in review_data['top_reviews'][:2]:  # Show top 2 reviews
                    st.write(f"- {review.get('text', '')[:100]}...")
    
    # Features
    features = enriched_data.get('features', [])
    if features:
        st.write("**Features:**")
        for feature in features:
            st.write(f"- {feature}")

def main():
    # Header
    st.markdown('<h1 class="main-header">🍽️ Restaurant Agent AI</h1>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("Quick Actions")
        
        # Quick search
        st.subheader("Quick Reservation Search")
        quick_date = st.date_input("Date", value=datetime.now() + timedelta(days=1))
        quick_time = st.time_input("Time", value=datetime.strptime("19:00", "%H:%M").time())
        quick_party = st.number_input("Party Size", min_value=1, max_value=20, value=2)
        quick_cuisine = st.selectbox("Cuisine", ["Any", "Italian", "American", "Japanese", "Chinese", "Mexican"])
        
        if st.button("Search Reservations"):
            search_data = {
                "date": quick_date.strftime("%Y-%m-%d"),
                "time": quick_time.strftime("%H:%M"),
                "party_size": quick_party,
                "cuisine": quick_cuisine if quick_cuisine != "Any" else None
            }
            
            response = call_api("/reservations/search", data=search_data)
            if response and 'reservations' in response:
                st.session_state.current_context['reservations'] = response['reservations']
                st.success(f"Found {len(response['reservations'])} reservations!")
        
        # Quick menu lookup
        st.subheader("Quick Menu Lookup")
        restaurant_name = st.text_input("Restaurant Name")
        if st.button("Get Menu"):
            if restaurant_name:
                response = call_api(f"/menus/{restaurant_name}")
                if response and 'menu' in response:
                    st.session_state.current_context['menu'] = response['menu']
                    st.success("Menu retrieved!")
                    
                    # Display the menu immediately
                    display_menu(response['menu'])
        
        # Show available restaurants
        st.write("**Available restaurants:** Bella Italia, Caesars, Trattoria Roma, Pasta Palace")
        
        # Quick restaurant info
        st.subheader("Restaurant Information")
        info_restaurant = st.text_input("Restaurant Name (for info)")
        if st.button("Get Info"):
            if info_restaurant:
                response = call_api("/enrich", method="POST", data={
                    "restaurant_name": info_restaurant,
                    "sources": ["eater", "yelp", "google"]
                })
                if response and 'enriched_data' in response:
                    st.session_state.current_context['enriched_data'] = response['enriched_data']
                    st.success("Information retrieved!")
    
    # Main chat area
    st.subheader("Chat with Restaurant Agent")
    
    # Debug info (only shown in development)
    if os.getenv("DEBUG", "True").lower() == "true":
        if st.checkbox("Show Debug Info"):
            st.write(f"Processing: {st.session_state.processing_input}")
            st.write(f"Last Input: {st.session_state.last_input}")
            st.write(f"Message Count: {len(st.session_state.messages)}")
    
    # Display chat history
    for message in st.session_state.messages:
        logger.info(message)
        display_chat_message(message['content'], message['is_user'])
    
    # Chat input
    input_key = "chat_input_clear" if st.session_state.clear_input else "chat_input"
    user_input = st.text_input("Ask me anything about restaurants, reservations, or menus:", key=input_key)
    
    # Handle user input
    current_time = datetime.now()
    if (user_input and 
        user_input != st.session_state.last_input and 
        not st.session_state.processing_input and
        (st.session_state.last_input_time is None or 
         (current_time - st.session_state.last_input_time).total_seconds() > 1)):
        
        # Prevent duplicate processing
        st.session_state.last_input = user_input
        st.session_state.last_input_time = current_time
        st.session_state.processing_input = True
        
        # Add user message to history
        st.session_state.messages.append({
            'content': user_input,
            'is_user': True,
            'timestamp': datetime.now()
        })
        
        # Get agent response
        with st.spinner("Thinking..."):
            response = chat_with_agent(user_input)
        
        if response:
            # Add agent response to history
            st.session_state.messages.append({
                'content': response.get('response', 'Sorry, I encountered an error.'),
                'is_user': False,
                'timestamp': datetime.now(),
                'data': response.get('data'),
                'suggestions': response.get('suggestions', [])
            })
        
        st.session_state.processing_input = False
        st.session_state.clear_input = True
    else:
        # Reset processing flag if no input is being processed
        st.session_state.processing_input = False
        st.session_state.clear_input = False
    
    # Display latest message and suggestions
    if st.session_state.messages:
        latest_message = st.session_state.messages[-1]
        if not latest_message['is_user']:
            display_chat_message(latest_message['content'], False)
            
            # Display suggestions
            suggestions = latest_message.get('suggestions', [])
            if suggestions:
                selected_suggestion = display_suggestions(suggestions)
                current_time = datetime.now()
                if (selected_suggestion and 
                    selected_suggestion != st.session_state.last_input and
                    not st.session_state.processing_input and
                    (st.session_state.last_input_time is None or 
                     (current_time - st.session_state.last_input_time).total_seconds() > 1)):
                    
                    st.session_state.messages.append({
                        'content': selected_suggestion,
                        'is_user': True,
                        'timestamp': current_time
                    })
                    st.session_state.last_input = selected_suggestion
                    st.session_state.last_input_time = current_time
            
            # Display data if available
            data = latest_message.get('data')
            if data:
                if 'reservations' in data:
                    display_reservations(data['reservations'])
                elif 'menu' in data:
                    display_menu(data['menu'])
                elif 'enriched_data' in data:
                    display_restaurant_info(data['enriched_data'])
    
    # Clear chat button
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.current_context = {}
        st.session_state.last_input = None
        st.session_state.last_input_time = None
        st.session_state.processing_input = False
        st.session_state.clear_input = True

if __name__ == "__main__":
    main()
