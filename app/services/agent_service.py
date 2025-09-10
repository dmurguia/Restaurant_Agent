import logging
import openai
import json
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
import os
from dotenv import load_dotenv

from app.services.reservation_service import ReservationService
from app.services.menu_service import MenuService
from app.services.enrichment_service import EnrichmentService
from app.services.call_service import CallService

load_dotenv()
logger = logging.getLogger("agent_service")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)


class RestaurantAgent:
    def __init__(self):
        # Initialize OpenAI client only if API key is available
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "your_openai_api_key_here":
            try:
                self.openai_client = openai.OpenAI(api_key=api_key)
                self.use_openai = True
            except:
                self.openai_client = None
                self.use_openai = False
        else:
            self.openai_client = None
            self.use_openai = False
            
        self.reservation_service = ReservationService()
        self.menu_service = MenuService()
        self.enrichment_service = EnrichmentService()
        self.call_service = CallService()
        
        # Intent patterns for classification
        self.intent_patterns = {
            "reservation_search": [
                r"reservation", r"book", r"table", r"available", r"friday", r"saturday",
                r"dinner", r"lunch", r"party", r"people", r"time", r"date"
            ],
            "menu_request": [
                r"menu", r"dish", r"food", r"pasta", r"steak", r"pizza", r"compare",
                r"price", r"what.*serve", r"offer", r"pho", r"vietnamese", r"italian", 
                r"chinese", r"japanese", r"mexican", r"indian", r"restaurant", r"restaurants",
                r"show me", r"find", r"search for", r"what.*restaurants"
            ],
            "restaurant_info": [
                r"info", r"about", r"review", r"rating", r"eater", r"yelp", r"google",
                r"enrich", r"details", r"description"
            ],
            "call_restaurant": [
                r"call", r"phone", r"speak", r"talk", r"contact", r"ring"
            ]
        }

    async def process_message(self, message: str, user_id: Optional[str] = None, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Main method to process user messages and determine appropriate actions"""
        logger.info(f"Processing message: {message}")
        
        # Classify intent
        intent = self._classify_intent(message.lower())
        logger.info(f"Classified intent: {intent}")
        
        # Extract entities
        entities = self._extract_entities(message)
        logger.info(f"Extracted entities: {entities}")

        # Process based on intent
        if intent == "reservation_search":
            return await self._handle_reservation_search(message, entities, context)
        elif intent == "menu_request":
            return await self._handle_menu_request(message, entities, context)
        elif intent == "restaurant_info":
            return await self._handle_restaurant_info(message, entities, context)
        elif intent == "call_restaurant":
            return await self._handle_call_request(message, entities, context)
        else:
            return await self._handle_general_query(message, context)

    def _classify_intent(self, message: str) -> str:
        """Classify the intent of the user message"""
        scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = sum(1 for pattern in patterns if re.search(pattern, message))
            scores[intent] = score
        
        # Return the intent with highest score, or "general" if no clear intent
        max_score = max(scores.values())
        logger.info(f"Intent scores: {scores}")
        
        # Print intent classification for debugging
        print(f"Intent classification: {self.intent_patterns}")
        
        if max_score > 0:
            return max(scores, key=scores.get)
        return "general"

    def _extract_entities(self, message: str) -> Dict[str, Any]:
        """Extract entities from the message using OpenAI or fallback to regex"""
        if self.use_openai and self.openai_client:
            try:
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "Extract restaurant-related entities from the user message. Return as JSON with keys: restaurant_name, date, time, party_size, cuisineation, special_requests"},
                        {"role": "user", "content": message}
                    ],
                    temperature=0.1
                )
                
                entities = json.loads(response.choices[0].message.content)
                return entities
            except:
                # Fallback to simple regex extraction
                return self._simple_entity_extraction(message)
        else:
            # Use simple regex extraction when OpenAI is not available
            return self._simple_entity_extraction(message)

    def _simple_entity_extraction(self, message: str) -> Dict[str, Any]:
        """Simple regex-based entity extraction as fallback"""
        entities = {}
        
        # Extract party size
        party_match = re.search(r'(\d+)\s*(?:people|person|party)', message.lower())
        if party_match:
            entities['party_size'] = int(party_match.group(1))
        
        # Extract time
        time_match = re.search(r'(\d{1,2}):?(\d{2})?\s*(am|pm)?', message.lower())
        if time_match:
            entities['time'] = time_match.group(0)
        
        # Extract date
        date_match = re.search(r'(friday|saturday|sunday|monday|tuesday|wednesday|thursday)', message.lower())
        if date_match:
            entities['date'] = date_match.group(1)
        
        # Extract cuisine types
        cuisine_patterns = {
            'pizza': r'\b(pizza|pizzeria|slice)\b',
            'pho': r'\b(pho|vietnamese)\b',
            'italian': r'\b(italian|pasta|trattoria)\b',
            'chinese': r'\b(chinese|dim sum|szechuan|cantonese)\b',
            'japanese': r'\b(japanese|sushi|ramen|izakaya)\b',
            'mexican': r'\b(mexican|taco|burrito|enchilada)\b',
            'indian': r'\b(indian|curry|tandoori|naan)\b',
            'thai': r'\b(thai|thailand)\b',
            'korean': r'\b(korean|korea)\b',
            'french': r'\b(french|france)\b',
            'american': r'\b(american|usa|burger|steak)\b',
            'mediterranean': r'\b(mediterranean|greek|lebanese)\b'
        }
        
        for cuisine, pattern in cuisine_patterns.items():
            if re.search(pattern, message.lower()):
                entities['cuisine'] = cuisine
                break
        
        # Extract cities and locations
        city_patterns = {
            'san francisco': r'\b(san francisco|sf|frisco)\b',
            'new york': r'\b(new york|nyc|ny|manhattan|brooklyn|queens)\b',
            'los angeles': r'\b(los angeles|la|hollywood|venice)\b',
            'chicago': r'\b(chicago|chi|loop|river north)\b',
            'el paso': r'\b(el paso)\b',
            'austin': r'\b(austin)\b',
            'houston': r'\b(houston)\b',
            'dallas': r'\b(dallas)\b',
            'miami': r'\b(miami)\b',
            'seattle': r'\b(seattle)\b',
            'portland': r'\b(portland)\b',
            'denver': r'\b(denver)\b',
            'phoenix': r'\b(phoenix)\b',
            'las vegas': r'\b(las vegas|vegas)\b',
            'atlanta': r'\b(atlanta)\b',
            'boston': r'\b(boston)\b',
            'washington': r'\b(washington|dc|washington dc)\b'
        }
        
        location_patterns = {
            'tenderloin': r'\b(tenderloin|tl)\b',
            'mission': r'\b(mission district|mission)\b',
            'chinatown': r'\b(chinatown)\b',
            'north beach': r'\b(north beach)\b',
            'hayes valley': r'\b(hayes valley)\b',
            'pacific heights': r'\b(pacific heights)\b',
            'greenwich village': r'\b(greenwich village|west village)\b',
            'east village': r'\b(east village)\b',
            'carroll gardens': r'\b(carroll gardens)\b'
        }
        
        # First check for cities
        for city, pattern in city_patterns.items():
            if re.search(pattern, message.lower()):
                entities['city'] = city
                break
        
        # Then check for specific neighborhoods/locations
        for location, pattern in location_patterns.items():
            if re.search(pattern, message.lower()):
                entities['location'] = location
                break
        
        # Extract restaurant names (simple pattern) - but not if it's a cuisine type
        restaurant_match = re.search(r'(?:at|from|of)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', message)
        if restaurant_match:
            potential_name = restaurant_match.group(1)
            # Don't treat cuisine types as restaurant names
            cuisine_indicators = ['restaurants', 'restaurant', 'food', 'cuisine', 'kitchen', 'cafe', 'diner']
            if not any(indicator in potential_name.lower() for indicator in cuisine_indicators):
                entities['restaurant_name'] = potential_name
        
        return entities

    def _extract_city_from_location(self, location: Optional[str]) -> Optional[str]:
        """Extract city from location if it's a city name"""
        if not location:
            return None
        
        location_lower = location.lower()
        
        # Map locations to cities
        location_to_city = {
            'tenderloin': 'san francisco',
            'mission': 'san francisco',
            'chinatown': 'san francisco',
            'north beach': 'san francisco',
            'hayes valley': 'san francisco',
            'pacific heights': 'san francisco',
            'greenwich village': 'new york',
            'west village': 'new york',
            'east village': 'new york',
            'carroll gardens': 'new york'
        }
        
        return location_to_city.get(location_lower)

    async def _handle_reservation_search(self, message: str, entities: Dict, context: Optional[Dict]) -> Dict[str, Any]:
        """Handle reservation search requests"""

        # Goal, for search_availability, hit resy integration only and return results.
        try:
            # Search for reservations
            reservations = await self.reservation_service.search_availability(
                restaurant_name=entities.get('restaurant_name'),
                date=entities.get('date'),
                time=entities.get('time'),
                party_size=entities.get('party_size'),
                cuisine=entities.get('cuisine'),
                location=entities.get('location') or entities.get('city')
            )

            logger.info(f"Found reservations: {reservations}")
            
            # Handle case when no reservations are found
            if not reservations or len(reservations) == 0:
                cuisine = entities.get('cuisine', 'restaurants')
                location = entities.get('location', 'San Francisco')
                
                response = f"I apologize, but I couldn't find any available {cuisine} restaurants in {location} at the moment. This might be due to high demand or API limitations. Please try:\n\n• Searching for a different cuisine type\n• Trying a different location or neighborhood\n• Calling restaurants directly to check availability\n• Searching during different times"
                
                return {
                    "response": response,
                    "suggestions": [
                        "Try Italian restaurants",
                        "Search in a different area", 
                        "Call restaurants directly",
                        "Try a different time"
                    ],
                    "data": {"reservations": []}
                }
            
            # Prepare structured data for AI response
            restaurant_summary = []
            for res in reservations[:10]:  # Limit to top 10 for AI processing
                restaurant_summary.append({
                    "name": res.get("restaurant_name", "Unknown"),
                    "cuisine": res.get("cuisine", "Unknown"),
                    "rating": res.get("rating", 0),
                    "price_range": res.get("price_range", "Unknown"),
                    "location": res.get("location", "Unknown"),
                    "platform": res.get("platform", "Unknown")
                })
            
            # Generate response using AI
            response = await self._generate_ai_response(
                message, 
                "reservation_search", 
                {
                    "restaurants": restaurant_summary,
                    "total_count": len(reservations),
                    "search_criteria": {
                        "cuisine": entities.get('cuisine'),
                        "location": entities.get('location'),
                        "date": entities.get('date'),
                        "time": entities.get('time'),
                        "party_size": entities.get('party_size')
                    }
                }
            )
            
            suggestions = [
                "Book a reservation",
                "Show me more options",
                "Call the restaurant directly",
                "Compare with other restaurants"
            ]
            
            return {
                "response": response,
                "suggestions": suggestions,
                "data": {"reservations": reservations}
            }
            
        except Exception as e:
            return {
                "response": f"I encountered an error while searching for reservations: {str(e)}",
                "suggestions": ["Try again", "Search for a different time", "Call the restaurant directly"],
                "data": None
            }

    async def _handle_menu_request(self, message: str, entities: Dict, context: Optional[Dict]) -> Dict[str, Any]:
        """Handle menu-related requests"""
        try:
            restaurant_name = entities.get('restaurant_name')
            cuisine = entities.get('cuisine')
            location = entities.get('location')
            
            # If no specific restaurant, search by cuisine and location
            if not restaurant_name:
                if cuisine or location:
                    # Search for menus by cuisine/location
                    menus = await self.menu_service.search_menus(
                        cuisine=cuisine,
                        location=location,
                        city=entities.get('city') or self._extract_city_from_location(location)
                    )
                    
                    if menus:
                        # Return first menu as example
                        menu = menus[0]
                        city_name = entities.get('city') or self._extract_city_from_location(location) or 'San Francisco'
                        response = f"I found {len(menus)} restaurants with {cuisine or 'local'} cuisine in {city_name.title()}. Here's the menu for {menu['restaurant']}:"
                        
                        suggestions = [
                            f"Show me more {cuisine or 'local'} restaurants",
                            f"Show me the full menu for {menu['restaurant']}",
                            "Search for a different cuisine",
                            "Find restaurants in a different area"
                        ]
                        
                        return {
                            "response": response,
                            "suggestions": suggestions,
                            "data": {"menu": menu, "restaurant_name": menu['restaurant']}
                        }
                    else:
                        return {
                            "response": f"I couldn't find any {cuisine or 'local'} restaurants in {location or 'San Francisco'}. Try searching for a specific restaurant name.",
                            "suggestions": ["Search for Italian restaurants", "Search for Chinese restaurants", "Search for Vietnamese restaurants"],
                            "data": None
                        }
                else:
                    return {
                        "response": "Which restaurant's menu would you like to see? You can also ask for menus by cuisine type (e.g., 'Show me Pho restaurants in San Francisco').",
                        "suggestions": ["Pho restaurants in San Francisco", "Italian restaurants", "Chinese restaurants", "Search by location"],
                        "data": None
                    }
            
            # Get specific restaurant menu
            menu = await self.menu_service.get_restaurant_info(restaurant_name)
            
            if not menu:
                return {
                    "response": f"I couldn't find a menu for {restaurant_name}. Try searching by cuisine type instead.",
                    "suggestions": ["Pho restaurants in San Francisco", "Italian restaurants", "Chinese restaurants"],
                    "data": None
                }
            
            # Generate response
            response = await self._generate_ai_response(
                message, 
                "menu_request", 
                {"menu": menu, "restaurant_name": restaurant_name}
            )
            
            suggestions = [
                "Compare with another restaurant",
                "Show me the full menu",
                "What are the most popular dishes?",
                "Show me vegetarian options"
            ]
            
            return {
                "response": response,
                "suggestions": suggestions,
                "data": {"menu": menu, "restaurant_name": restaurant_name}
            }
            
        except Exception as e:
            logger.error(f"Error handling menu request: {e}")
            return {
                "response": f"I couldn't retrieve the menu: {str(e)}",
                "suggestions": ["Try a different restaurant", "Search by cuisine type", "Check their website"],
                "data": None
            }

    async def _handle_restaurant_info(self, message: str, entities: Dict, context: Optional[Dict]) -> Dict[str, Any]:
        """Handle restaurant information requests"""
        try:
            restaurant_name = entities.get('restaurant_name')
            
            if not restaurant_name:
                return {
                    "response": "Which restaurant would you like information about?",
                    "suggestions": ["Bella Italia", "Trattoria Roma", "Pasta Palace"],
                    "data": None
                }
            
            # Enrich restaurant information
            enriched_data = await self.enrichment_service.enrich_restaurant(
                restaurant_name, 
                ["eater", "yelp", "google"]
            )
            
            # Generate response
            response = await self._generate_ai_response(
                message, 
                "restaurant_info", 
                {"enriched_data": enriched_data, "restaurant_name": restaurant_name}
            )
            
            suggestions = [
                "Show me reviews",
                "Check availability",
                "Show me the menu",
                "Call the restaurant"
            ]
            
            return {
                "response": response,
                "suggestions": suggestions,
                "data": {"enriched_data": enriched_data, "restaurant_name": restaurant_name}
            }
            
        except Exception as e:
            return {
                "response": f"I couldn't retrieve restaurant information: {str(e)}",
                "suggestions": ["Try a different restaurant", "Search for reviews manually"],
                "data": None
            }

    async def _handle_call_request(self, message: str, entities: Dict, context: Optional[Dict]) -> Dict[str, Any]:
        """Handle restaurant call requests"""
        try:
            restaurant_name = entities.get('restaurant_name')
            
            if not restaurant_name:
                return {
                    "response": "Which restaurant would you like me to call?",
                    "suggestions": ["Bella Italia", "Trattoria Roma", "Pasta Palace"],
                    "data": None
                }
            
            # For demo purposes, simulate a call
            call_result = {
                "status": "simulated",
                "restaurant": restaurant_name,
                "message": f"I'll call {restaurant_name} to check availability for you."
            }
            
            response = await self._generate_ai_response(
                message, 
                "call_request", 
                {"call_result": call_result, "restaurant_name": restaurant_name}
            )
            
            suggestions = [
                "Book the reservation",
                "Try a different time",
                "Check another restaurant",
                "Show me the menu"
            ]
            
            return {
                "response": response,
                "suggestions": suggestions,
                "data": {"call_result": call_result, "restaurant_name": restaurant_name}
            }
            
        except Exception as e:
            return {
                "response": f"I couldn't make the call: {str(e)}",
                "suggestions": ["Try calling manually", "Check online availability"],
                "data": None
            }

    async def _handle_general_query(self, message: str, context: Optional[Dict]) -> Dict[str, Any]:
        """Handle general queries"""
        response = await self._generate_ai_response(message, "general", {})
        
        suggestions = [
            "Search for reservations",
            "Show me restaurant menus",
            "Get restaurant information",
            "Call a restaurant"
        ]
        
        return {
            "response": response,
            "suggestions": suggestions,
            "data": None
        }

    async def _generate_ai_response(self, user_message: str, intent: str, data: Dict) -> str:
        """Generate AI response based on intent and data"""
        if self.use_openai and self.openai_client:
            try:
                system_prompt = self._get_system_prompt(intent)
                
                # Handle empty data gracefully
                if not data or (isinstance(data, dict) and not data.get('restaurants', [])):
                    return self._get_fallback_response(intent, data)
                
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"User message: {user_message}\nData: {json.dumps(data, indent=2)}"}
                    ],
                    temperature=0.7
                )
                
                return response.choices[0].message.content
                
            except Exception as e:
                logger.error(f"Error generating AI response: {e}")
                return self._get_fallback_response(intent, data)
        else:
            return self._get_fallback_response(intent, data)
    
    def _get_fallback_response(self, intent: str, data: Dict) -> str:
        """Get fallback response when OpenAI is not available"""
        # Check if we have restaurant data
        has_restaurants = data and isinstance(data, dict) and data.get('restaurants', [])
        
        if intent == "reservation_search":
            if has_restaurants:
                return "I found several great restaurants that match your criteria! Here are some standout options with excellent ratings and unique offerings. Check out the restaurant cards below to see available reservation times and book your table."
            else:
                return "I apologize, but I couldn't find any available restaurants matching your criteria at the moment. Please try searching for a different cuisine type or location, or call restaurants directly to check availability."
        
        responses = {
            "menu_request": "Here's the menu you requested! You can see all the dishes, prices, and dietary information in the menu display below.",
            "restaurant_info": "I can enrich restaurant information by gathering reviews, ratings, and details from multiple sources to give you comprehensive insights.",
            "call_request": "I can help you call restaurants directly to check availability or make reservations. Just let me know which restaurant and when you'd like to dine.",
            "general": "I'm your Restaurant Agent AI! I can help you with reservations, menus, restaurant information, and even calling restaurants. What would you like to do?"
        }
        
        return responses.get(intent, responses["general"])

    def _get_system_prompt(self, intent: str) -> str:
        """Get appropriate system prompt based on intent"""
        prompts = {
            "reservation_search": """You are a helpful restaurant agent. The user is looking for reservations. 
            Format your response as clean bullet points with ONE bullet per restaurant:
            
            • Start with a brief introduction about the search results
            • Then create ONE bullet point for each restaurant (3-5 restaurants max) in this format:
              • **Restaurant Name** - Brief one-liner description of what makes it special (cuisine, atmosphere, signature dish, or unique feature). Rating: X.X stars, Price: $X
            
            DO NOT include:
            - Full addresses (just mention neighborhood/area if relevant)
            - Repetitive cuisine information
            - Sub-bullets or nested formatting
            - Specific reservation times
            
            DO include:
            - One compelling reason to visit each restaurant
            - Rating and price range
            - What makes each place unique or special
            
            End with a note that detailed reservation times and booking options are available in the restaurant cards below.""",
            
            "menu_request": """You are a helpful restaurant agent. The user is asking about restaurant menus. 
            Provide a brief, friendly response that introduces the restaurant and mentions that the full menu 
            is displayed below. Be conversational and helpful, but keep the text response concise since 
            the detailed menu will be shown in the menu display component.""",
            
            "restaurant_info": """You are a helpful restaurant agent. The user is asking about restaurant information. 
            Provide comprehensive information about the restaurant including reviews, ratings, and details. 
            Be informative and engaging.""",
            
            "call_request": """You are a helpful restaurant agent. The user wants to call a restaurant. 
            Explain that you can help them call the restaurant to check availability or make a reservation. 
            Be reassuring and helpful.""",
            
            "general": """You are a helpful restaurant agent. You can help users with reservations, menus, 
            restaurant information, and calling restaurants. Be friendly, helpful, and concise in your responses. 
            Guide users to the appropriate service without being overly verbose."""
        }
        
        return prompts.get(intent, prompts["general"])
