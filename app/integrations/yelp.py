import asyncio
import json
from typing import Dict, Any, List, Optional
import requests
import os
from dotenv import load_dotenv
import aiohttp
from datetime import datetime

# Load environment variables with explicit path
config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.env')
load_dotenv(config_path)

class YelpIntegration:
    def __init__(self):
        self.api_key = os.getenv("YELP_API_KEY")
        self.base_url = "https://api.yelp.com/v3"
        self.session = requests.Session()
        
        print(f"Yelp API Key loaded: {self.api_key[:20] if self.api_key else 'None'}...")
        print(f"API Key length: {len(self.api_key) if self.api_key else 0}")
        
        if self.api_key:
            # Clean the API key (remove any whitespace)
            self.api_key = self.api_key.strip()
            self.session.headers.update({
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            })
            print(f"Authorization header set: Bearer {self.api_key[:20]}...")
        else:
            print(f"Warning: YELP_API_KEY not found in environment variables")
            print(f"Config path tried: {config_path}")
            print(f"Current working directory: {os.getcwd()}")

    async def search_restaurants(
        self,
        term: Optional[str] = None,
        location: Optional[str] = None,
        cuisine: Optional[str] = None,
        price_range: Optional[str] = None,
        limit: int = 20,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        radius: Optional[int] = None,
        categories: Optional[str] = None,
        sort_by: str = "best_match"
    ) -> List[Dict[str, Any]]:
        """Search for restaurants using Yelp Fusion API"""
        
        if not self.api_key:
            print("No Yelp API key available, falling back to mock data")
            return await self._mock_search_results(term, location, cuisine, price_range, limit, radius=radius, latitude=latitude, longitude=longitude)
        
        try:
            # Build search parameters
            params = {
                'term': term or 'restaurants',
                'limit': min(limit, 50),  # Yelp max is 50
                'sort_by': sort_by
            }
            
            # Add location parameters
            if latitude and longitude:
                params['latitude'] = latitude
                params['longitude'] = longitude
            elif location:
                params['location'] = location
            
            # Add radius if specified (0 to 40000 meters)
            if radius is not None:
                params['radius'] = min(max(radius, 0), 40000)
            
            # Add categories if specified (replaces cuisine)
            if categories:
                params['categories'] = categories
            elif cuisine:
                # Map common cuisine types to Yelp categories
                cuisine_mapping = {
                    'italian': 'italian',
                    'chinese': 'chinese',
                    'mexican': 'mexican',
                    'japanese': 'japanese',
                    'indian': 'indpak',
                    'thai': 'thai',
                    'french': 'french',
                    'american': 'newamerican',
                    'pizza': 'pizza',
                    'sushi': 'sushi',
                    'steakhouse': 'steak',
                    'seafood': 'seafood'
                }
                if cuisine.lower() in cuisine_mapping:
                    params['categories'] = cuisine_mapping[cuisine.lower()]
            
            # Add price filter (1,2,3,4 for $,$$,$$$,$$$$)
            if price_range:
                # Convert price range string to comma-separated list
                if isinstance(price_range, str) and ',' in price_range:
                    params['price'] = price_range
                elif price_range in ['1', '2', '3', '4']:
                    params['price'] = price_range
            
            # Make API call
            print(f"Making Yelp API request with params: {params}")
            print(f"Request URL: {self.base_url}/businesses/search")
            print(f"Headers: {dict(self.session.headers)}")
            
            response = self.session.get(f"{self.base_url}/businesses/search", params=params)
            print(f"Response status: {response.status_code}")
            print(f"Response headers: {dict(response.headers)}")
            
            if response.status_code != 200:
                print(f"Response text: {response.text}")
            
            response.raise_for_status()
            
            data = response.json()
            businesses = data.get('businesses', [])
            
            # Transform and enrich the results
            enriched_results = []
            for i, business in enumerate(businesses):
                try:
                    enriched_business = await self._enrich_business_data(business)
                    enriched_results.append(enriched_business)
                except Exception as e:
                    print(f"Error enriching business {i}: {e}")
                    print(f"Business data type: {type(business)}")
                    print(f"Business data: {business}")
                    # Add the raw business data if enrichment fails
                    enriched_results.append(business)
            
            return enriched_results
            
        except Exception as e:
            print(f"Error searching Yelp API: {str(e)}")
            print(f"Falling back to mock data for: term={term}, location={location}, cuisine={cuisine}")
            # Fallback to mock data
            return await self._mock_search_results(term, location, cuisine, price_range, limit)

    async def search_reservations(
        self,
        term: Optional[str] = None,
        location: Optional[str] = None,
        cuisine: Optional[str] = None,
        reservation_date: Optional[str] = None,
        reservation_time: Optional[str] = None,
        reservation_covers: int = 2,
        limit: int = 20,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        radius: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Search for restaurants that support reservations using Yelp Fusion API"""
        
        try:
            print(f"DEBUG: search_reservations called with location='{location}', cuisine='{cuisine}'")
            
            # Use the regular Yelp Fusion API to find restaurants that support reservations
            # The basic API doesn't provide real-time availability, but we can find reservable restaurants
            params = {
                'term': term or 'restaurant',
                'limit': limit,
                'sort_by': 'best_match'
            }
            
            if location:
                params['location'] = location
            elif latitude and longitude:
                params['latitude'] = latitude
                params['longitude'] = longitude
                params['radius'] = radius or 32200
            
            if cuisine:
                # Map cuisine to Yelp categories
                cuisine_mapping = {
                    'italian': 'italian',
                    'chinese': 'chinese',
                    'japanese': 'japanese',
                    'mexican': 'mexican',
                    'indian': 'indpak',
                    'french': 'french',
                    'thai': 'thai',
                    'american': 'tradamerican',
                    'korean': 'korean',
                    'vietnamese': 'vietnamese'
                }
                params['categories'] = cuisine_mapping.get(cuisine.lower(), cuisine)
            
            # Add attributes to find restaurants that support reservations
            # Note: This is the best we can do with the basic Yelp Fusion API
            params['attributes'] = 'reservation'
            
            print(f"Making Yelp Fusion API request with params: {params}")
            print(f"Request URL: {self.base_url}/businesses/search")
            
            response = self.session.get(f"{self.base_url}/businesses/search", params=params)
            print(f"Response status: {response.status_code}")
            
            if response.status_code != 200:
                print(f"Response text: {response.text}")
                # If attributes=reservation fails, try without it
                print("Trying without reservation attributes...")
                params.pop('attributes', None)
                response = self.session.get(f"{self.base_url}/businesses/search", params=params)
                print(f"Response status (retry): {response.status_code}")
            
            response.raise_for_status()
            
            data = response.json()
            businesses = data.get('businesses', [])
            
            print(f"Found {len(businesses)} restaurants")
            
            # Transform and enrich the results
            enriched_results = []
            for business in businesses:
                try:
                    enriched_business = await self._enrich_business_data(business)
                    enriched_results.append(enriched_business)
                except Exception as e:
                    print(f"Error enriching business: {e}")
                    enriched_results.append(business)
            
            return enriched_results
            
        except Exception as e:
            print(f"Error searching Yelp API: {e}")
            # Fall back to regular search
            print(f"Falling back to regular Yelp search")
            return await self.search_restaurants(term, location, cuisine, None, limit, latitude, longitude, radius)


    async def get_restaurant_details(self, restaurant_id: str) -> Dict[str, Any]:
        """Get detailed restaurant information from Yelp"""
        
        if not self.api_key:
            return await self._get_mock_restaurant_details(restaurant_id)
        
        try:
            # Get business details
            response = self.session.get(f"{self.base_url}/businesses/{restaurant_id}")
            response.raise_for_status()
            
            business_data = response.json()
            
            # Get reviews
            reviews = await self.get_reviews(restaurant_id, limit=3)
            
            # Get photos
            photos = await self.get_photos(restaurant_id)
            
            # Combine all data
            enriched_data = {
                "id": business_data.get('id'),
                "name": business_data.get('name'),
                "cuisine": self._extract_primary_cuisine(business_data.get('categories', [])),
                "price_range": business_data.get('price'),
                "rating": business_data.get('rating'),
                "review_count": business_data.get('review_count'),
                "address": self._format_address(business_data.get('location', {})),
                "phone": business_data.get('phone'),
                "website": business_data.get('url'),
                "yelp_url": business_data.get('url'),
                "hours": self._format_hours(business_data.get('hours', [])),
                "categories": [cat.get('title') for cat in business_data.get('categories', [])],
                "features": self._extract_features(business_data),
                "coordinates": business_data.get('coordinates', {}),
                "photos": photos,
                "reviews": reviews,
                "is_open_now": business_data.get('hours', [{}])[0].get('is_open_now', False) if business_data.get('hours') else None,
                "menu_url": business_data.get('url'),  # Yelp business page has menu info
                "transactions": business_data.get('transactions', []),
                "price_level": business_data.get('price'),
                "distance": business_data.get('distance'),
                "alias": business_data.get('alias')
            }
            
            return enriched_data
            
        except Exception as e:
            print(f"Error getting restaurant details from Yelp: {str(e)}")
            return await self._get_mock_restaurant_details(restaurant_id)

    async def get_reviews(self, restaurant_id: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Get restaurant reviews from Yelp (up to 3)"""
        
        if not self.api_key:
            return await self._get_mock_reviews(restaurant_id, limit)
        
        try:
            response = self.session.get(f"{self.base_url}/businesses/{restaurant_id}/reviews")
            response.raise_for_status()
            
            data = response.json()
            reviews = data.get('reviews', [])
            
            # Transform reviews to match our format
            transformed_reviews = []
            for review in reviews[:limit]:
                transformed_review = {
                    "id": review.get('id'),
                    "rating": review.get('rating'),
                    "text": review.get('text'),
                    "date": review.get('time_created'),
                    "user": {
                        "name": review.get('user', {}).get('name'),
                        "image_url": review.get('user', {}).get('image_url'),
                        "review_count": review.get('user', {}).get('review_count')
                    },
                    "url": review.get('url'),
                    "useful_count": review.get('useful_count', 0),
                    "funny_count": review.get('funny_count', 0)
                }
                transformed_reviews.append(transformed_review)
            
            return transformed_reviews
            
        except Exception as e:
            print(f"Error getting reviews from Yelp: {str(e)}")
            return await self._get_mock_reviews(restaurant_id, limit)

    async def get_photos(self, restaurant_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get restaurant photos from Yelp business details"""
        
        if not self.api_key:
            return await self._get_mock_photos(restaurant_id, limit)
        
        try:
            # Get business details to access photos
            response = self.session.get(f"{self.base_url}/businesses/{restaurant_id}")
            response.raise_for_status()
            
            business_data = response.json()
            photos = business_data.get('photos', [])
            
            # Transform photos to match our format
            transformed_photos = []
            for i, photo_url in enumerate(photos[:limit]):
                photo = {
                    "id": f"photo_{i}",
                    "url": photo_url,
                    "caption": f"Restaurant photo {i+1}",
                    "category": "restaurant"
                }
                transformed_photos.append(photo)
            
            return transformed_photos
            
        except Exception as e:
            print(f"Error getting photos from Yelp: {str(e)}")
            return await self._get_mock_photos(restaurant_id, limit)

    async def search_by_category(
        self, 
        category: str, 
        location: str, 
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Search restaurants by Yelp category alias"""
        
        if not self.api_key:
            return await self._mock_search_results(None, location, category, None, limit)
        
        try:
            params = {
                'categories': category,
                'location': location,
                'limit': min(limit, 50),
                'sort_by': 'rating'
            }
            
            response = self.session.get(f"{self.base_url}/businesses/search", params=params)
            response.raise_for_status()
            
            data = response.json()
            businesses = data.get('businesses', [])
            
            # Transform and enrich results
            enriched_results = []
            for business in businesses:
                enriched_business = await self._enrich_business_data(business)
                enriched_results.append(enriched_business)
            
            return enriched_results
            
        except Exception as e:
            print(f"Error searching by category: {str(e)}")
            return await self._mock_search_results(None, location, category, None, limit)

    async def search_nearby(
        self, 
        latitude: float, 
        longitude: float, 
        radius: int = 1000,
        category: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Search for restaurants near coordinates"""
        
        if not self.api_key:
            return await self._mock_nearby_search(latitude, longitude, radius, limit)
        
        try:
            params = {
                'latitude': latitude,
                'longitude': longitude,
                'radius': radius,
                'limit': min(limit, 50),
                'sort_by': 'distance'
            }
            
            if category:
                params['categories'] = category
            
            response = self.session.get(f"{self.base_url}/businesses/search", params=params)
            response.raise_for_status()
            
            data = response.json()
            businesses = data.get('businesses', [])
            
            # Transform and enrich results
            enriched_results = []
            for business in businesses:
                enriched_business = await self._enrich_business_data(business)
                enriched_results.append(enriched_business)
            
            return enriched_results
            
        except Exception as e:
            print(f"Error searching nearby: {str(e)}")
            return await self._mock_nearby_search(latitude, longitude, radius, limit)

    async def get_business_hours(self, restaurant_id: str) -> Dict[str, str]:
        """Get business hours for a restaurant"""
        
        if not self.api_key:
            return await self._get_mock_hours(restaurant_id)
        
        try:
            response = self.session.get(f"{self.base_url}/businesses/{restaurant_id}")
            response.raise_for_status()
            
            business_data = response.json()
            hours = business_data.get('hours', [])
            
            if hours and len(hours) > 0:
                return self._format_hours(hours)
            else:
                return {"message": "Hours not available"}
                
        except Exception as e:
            print(f"Error getting business hours: {str(e)}")
            return await self._get_mock_hours(restaurant_id)

    async def get_autocomplete_suggestions(
        self, 
        text: str, 
        latitude: Optional[float] = None, 
        longitude: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """Get autocomplete suggestions for search terms"""
        
        if not self.api_key:
            return []
        
        try:
            params = {
                'text': text,
                'limit': 10
            }
            
            if latitude and longitude:
                params['latitude'] = latitude
                params['longitude'] = longitude
            
            response = self.session.get(f"{self.base_url}/autocomplete", params=params)
            response.raise_for_status()
            
            data = response.json()
            return data.get('terms', [])
            
        except Exception as e:
            print(f"Error getting autocomplete suggestions: {str(e)}")
            return []

    # Helper methods
    async def _enrich_business_data(self, business: Dict[str, Any]) -> Dict[str, Any]:
        """Enrich business data with additional information"""
        if not isinstance(business, dict):
            print(f"Warning: business is not a dict, it's {type(business)}: {business}")
            return {}
            
        return {
            "id": business.get('id'),
            "name": business.get('name'),
            "cuisine": self._extract_primary_cuisine(business.get('categories', [])),
            "rating": business.get('rating'),
            "price_range": business.get('price'),
            "location": business.get('location', {}).get('city', 'Unknown'),
            "review_count": business.get('review_count'),
            "categories": [cat.get('title') for cat in business.get('categories', [])],
            "address": self._format_address(business.get('location', {})),
            "phone": business.get('phone'),
            "url": business.get('url'),
            "coordinates": business.get('coordinates', {}),
            "distance": business.get('distance'),
            "is_open_now": business.get('hours', [{}])[0].get('is_open_now', False) if business.get('hours') else None,
            "photos": business.get('image_url'),
            "transactions": business.get('transactions', []),
            "price_level": business.get('price'),
            "alias": business.get('alias')
        }

    def _extract_primary_cuisine(self, categories: List[Dict[str, Any]]) -> str:
        """Extract the primary cuisine from categories"""
        if not categories:
            return "Restaurant"
        
        # Look for food-related categories first
        food_categories = ['restaurants', 'food', 'cafes', 'bars']
        for category in categories:
            alias = category.get('alias', '').lower()
            if any(food in alias for food in food_categories):
                continue
            return category.get('title', 'Restaurant')
        
        # If no specific cuisine found, return first category
        return categories[0].get('title', 'Restaurant')

    def _format_address(self, location: Dict[str, Any]) -> str:
        """Format address from location data"""
        parts = []
        if location.get('address1'):
            parts.append(location['address1'])
        if location.get('city'):
            parts.append(location['city'])
        if location.get('state'):
            parts.append(location['state'])
        if location.get('zip_code'):
            parts.append(location['zip_code'])
        
        return ', '.join(parts) if parts else 'Address not available'

    def _format_hours(self, hours_data: List[Dict[str, Any]]) -> Dict[str, str]:
        """Format business hours from Yelp data"""
        if not hours_data or not hours_data[0].get('open'):
            return {"message": "Hours not available"}
        
        hours = {}
        day_names = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        
        for day_info in hours_data[0].get('open', []):
            day = day_names[day_info.get('day', 0)]
            start = day_info.get('start', '')
            end = day_info.get('end', '')
            
            if start and end:
                # Convert 24-hour format to 12-hour format
                start_time = self._format_time(start)
                end_time = self._format_time(end)
                hours[day] = f"{start_time} - {end_time}"
            else:
                hours[day] = "Closed"
        
        return hours

    def _format_time(self, time_str: str) -> str:
        """Convert 24-hour time string to 12-hour format"""
        try:
            hour = int(time_str[:2])
            minute = time_str[2:4]
            
            if hour == 0:
                return f"12:{minute} AM"
            elif hour < 12:
                return f"{hour}:{minute} AM"
            elif hour == 12:
                return f"12:{minute} PM"
            else:
                return f"{hour - 12}:{minute} PM"
        except:
            return time_str

    def _extract_features(self, business_data: Dict[str, Any]) -> List[str]:
        """Extract available features from business data"""
        features = []
        
        # Check for delivery, takeout, etc.
        transactions = business_data.get('transactions', [])
        if 'delivery' in transactions:
            features.append('Delivery')
        if 'pickup' in transactions:
            features.append('Takeout')
        if 'restaurant_reservation' in transactions:
            features.append('Reservations')
        
        # Check for other features
        if business_data.get('price'):
            features.append(f"Price: {business_data['price']}")
        
        return features

    # Mock data fallbacks
    async def _mock_search_results(
        self,
        term: Optional[str],
        location: Optional[str],
        cuisine: Optional[str],
        price_range: Optional[str],
        limit: int,
        **kwargs  # Accept additional parameters like radius, latitude, etc.
    ) -> List[Dict[str, Any]]:
        """Generate mock search results for demonstration"""
        
        import random
        
        # Mock restaurants
        mock_restaurants = [
            {
                "id": "bella-italia-downtown",
                "name": "Bella Italia",
                "cuisine": "Italian",
                "rating": 4.5,
                "price_range": "$$",
                "location": "Downtown",
                "review_count": 234,
                "categories": ["Italian", "Pizza", "Pasta"]
            },
            {
                "id": "trattoria-roma-midtown",
                "name": "Trattoria Roma",
                "cuisine": "Italian",
                "rating": 4.3,
                "price_range": "$$",
                "location": "Midtown",
                "review_count": 156,
                "categories": ["Italian", "Family Style"]
            },
            {
                "id": "pasta-palace-uptown",
                "name": "Pasta Palace",
                "cuisine": "Italian",
                "rating": 4.7,
                "price_range": "$$$",
                "location": "Uptown",
                "review_count": 189,
                "categories": ["Italian", "Fine Dining"]
            },
            {
                "id": "steak-house-downtown",
                "name": "Steak House",
                "cuisine": "American",
                "rating": 4.6,
                "price_range": "$$$",
                "location": "Downtown",
                "review_count": 312,
                "categories": ["American", "Steakhouse"]
            },
            {
                "id": "sushi-bar-midtown",
                "name": "Sushi Bar",
                "cuisine": "Japanese",
                "rating": 4.4,
                "price_range": "$$",
                "location": "Midtown",
                "review_count": 198,
                "categories": ["Japanese", "Sushi"]
            },
            {
                "id": "curry-house-downtown",
                "name": "Curry House",
                "cuisine": "Indian",
                "rating": 4.5,
                "price_range": "$$",
                "location": "Downtown",
                "review_count": 267,
                "categories": ["Indian", "Curry"]
            },
            {
                "id": "spice-garden-midtown",
                "name": "Spice Garden",
                "cuisine": "Indian",
                "rating": 4.3,
                "price_range": "$$",
                "location": "Midtown",
                "review_count": 189,
                "categories": ["Indian", "Vegetarian"]
            },
            {
                "id": "bistro-francais-uptown",
                "name": "Bistro Français",
                "cuisine": "French",
                "rating": 4.6,
                "price_range": "$$$",
                "location": "Uptown",
                "review_count": 234,
                "categories": ["French", "Bistro"]
            },
            {
                "id": "cafe-paris-downtown",
                "name": "Café Paris",
                "cuisine": "French",
                "rating": 4.4,
                "price_range": "$$",
                "location": "Downtown",
                "review_count": 156,
                "categories": ["French", "Café"]
            },
            {
                "id": "dragon-palace-chinatown",
                "name": "Dragon Palace",
                "cuisine": "Chinese",
                "rating": 4.2,
                "price_range": "$$",
                "location": "Chinatown",
                "review_count": 312,
                "categories": ["Chinese", "Dim Sum"]
            },
            {
                "id": "golden-wok-midtown",
                "name": "Golden Wok",
                "cuisine": "Chinese",
                "rating": 4.1,
                "price_range": "$$",
                "location": "Midtown",
                "review_count": 198,
                "categories": ["Chinese", "Szechuan"]
            },
            {
                "id": "taco-fiesta-downtown",
                "name": "Taco Fiesta",
                "cuisine": "Mexican",
                "rating": 4.3,
                "price_range": "$$",
                "location": "Downtown",
                "review_count": 245,
                "categories": ["Mexican", "Tacos"]
            },
            {
                "id": "thai-spice-uptown",
                "name": "Thai Spice",
                "cuisine": "Thai",
                "rating": 4.4,
                "price_range": "$$",
                "location": "Uptown",
                "review_count": 178,
                "categories": ["Thai", "Spicy"]
            }
        ]
        
        # Filter results based on search criteria
        filtered_results = []
        
        for restaurant in mock_restaurants:
            # Filter by term
            if term and term.lower() not in restaurant["name"].lower():
                continue
            
            # Filter by cuisine
            if cuisine and cuisine.lower() not in restaurant["cuisine"].lower():
                continue
            
            # Filter by price range
            if price_range and price_range != restaurant["price_range"]:
                continue
            
            # Filter by location (more flexible matching)
            if location:
                location_lower = location.lower()
                restaurant_location = restaurant["location"].lower()
                # Check if location contains common city names or if it's a general match
                if (location_lower not in restaurant_location and 
                    not any(city in location_lower for city in ["san francisco", "sf", "new york", "nyc", "los angeles", "la"]) and
                    not any(city in restaurant_location for city in ["downtown", "midtown", "uptown", "chinatown"])):
                    continue
            
            filtered_results.append(restaurant)
        
        # Limit results
        return filtered_results[:limit]

    async def _get_mock_restaurant_details(self, restaurant_id: str) -> Dict[str, Any]:
        """Get mock restaurant details"""
        return {
            "id": restaurant_id,
            "name": "Bella Italia",
            "cuisine": "Italian",
            "price_range": "$$",
            "rating": 4.5,
            "review_count": 234,
            "address": "123 Main St, Downtown",
            "phone": "(555) 123-4567",
            "website": "https://bellaitalia.com",
            "yelp_url": "https://www.yelp.com/biz/bella-italia",
            "hours": {
                "monday": "11:00 AM - 10:00 PM",
                "tuesday": "11:00 AM - 10:00 PM",
                "wednesday": "11:00 AM - 10:00 PM",
                "thursday": "11:00 AM - 10:00 PM",
                "friday": "11:00 AM - 11:00 PM",
                "saturday": "11:00 AM - 11:00 PM",
                "sunday": "12:00 PM - 9:00 PM"
            },
            "categories": ["Italian", "Pizza", "Pasta"],
            "features": ["Delivery", "Takeout", "Outdoor Seating"],
            "coordinates": {"latitude": 40.7128, "longitude": -74.0060},
            "photos": [],
            "reviews": [],
            "is_open_now": True,
            "menu_url": "https://www.yelp.com/biz/bella-italia",
            "transactions": ["delivery", "pickup"],
            "price_level": "$$",
            "distance": 0.2,
            "alias": "bella-italia"
        }

    async def _get_mock_reviews(self, restaurant_id: str, limit: int) -> List[Dict[str, Any]]:
        """Get mock reviews"""
        reviews = [
            {
                "id": "review1",
                "rating": 5,
                "text": "Amazing Italian food! The pasta is homemade and the service is excellent. Highly recommend the carbonara.",
                "date": "2023-11-15",
                "user": {
                    "name": "Sarah M.",
                    "review_count": 45
                },
                "useful_count": 12,
                "funny_count": 2
            },
            {
                "id": "review2",
                "rating": 4,
                "text": "Great atmosphere and authentic Italian cuisine. A bit pricey but worth it for the quality.",
                "date": "2023-11-10",
                "user": {
                    "name": "Mike R.",
                    "review_count": 23
                },
                "useful_count": 8,
                "funny_count": 1
            },
            {
                "id": "review3",
                "rating": 5,
                "text": "Best Italian restaurant in the area. The tiramisu is to die for!",
                "date": "2023-11-08",
                "user": {
                    "name": "Jennifer L.",
                    "review_count": 67
                },
                "useful_count": 15,
                "funny_count": 3
            }
        ]
        
        return reviews[:limit]

    async def _get_mock_photos(self, restaurant_id: str, limit: int) -> List[Dict[str, Any]]:
        """Get mock photos"""
        photos = [
            {
                "id": "photo1",
                "url": "https://example.com/photo1.jpg",
                "caption": "Interior dining room",
                "category": "interior"
            },
            {
                "id": "photo2",
                "url": "https://example.com/photo2.jpg",
                "caption": "Pasta carbonara",
                "category": "food"
            },
            {
                "id": "photo3",
                "url": "https://example.com/photo3.jpg",
                "caption": "Outdoor seating area",
                "category": "exterior"
            }
        ]
        
        return photos[:limit]

    async def _get_mock_hours(self, restaurant_id: str) -> Dict[str, str]:
        """Get mock business hours"""
        return {
            "monday": "11:00 AM - 10:00 PM",
            "tuesday": "11:00 AM - 10:00 PM",
            "wednesday": "11:00 AM - 10:00 PM",
            "thursday": "11:00 AM - 10:00 PM",
            "friday": "11:00 AM - 11:00 PM",
            "saturday": "11:00 AM - 11:00 PM",
            "sunday": "12:00 PM - 9:00 PM"
        }

    async def _mock_nearby_search(
        self, 
        latitude: float, 
        longitude: float, 
        radius: int, 
        limit: int
    ) -> List[Dict[str, Any]]:
        """Mock nearby search results"""
        return [
            {
                "id": "nearby1",
                "name": "Bella Italia",
                "distance": 0.2,
                "rating": 4.5,
                "cuisine": "Italian"
            },
            {
                "id": "nearby2",
                "name": "Sushi Bar",
                "distance": 0.5,
                "rating": 4.4,
                "cuisine": "Japanese"
            }
        ]
