import asyncio
import json
from typing import Dict, Any, List, Optional
import requests
import os
from dotenv import load_dotenv

load_dotenv()

class YelpIntegration:
    def __init__(self):
        self.api_key = os.getenv("YELP_API_KEY")
        self.base_url = "https://api.yelp.com/v3"
        self.session = requests.Session()
        
        if self.api_key:
            self.session.headers.update({
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            })

    async def search_restaurants(
        self,
        term: Optional[str] = None,
        location: Optional[str] = None,
        cuisine: Optional[str] = None,
        price_range: Optional[str] = None,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Search for restaurants on Yelp"""
        
        try:
            # In a real implementation, this would call Yelp's API
            # For demo purposes, return mock data
            return await self._mock_search_results(term, location, cuisine, price_range, limit)
            
        except Exception as e:
            print(f"Error searching Yelp: {str(e)}")
            return []

    async def get_restaurant_details(self, restaurant_id: str) -> Dict[str, Any]:
        """Get detailed restaurant information from Yelp"""
        
        try:
            # Mock restaurant details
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
                "coordinates": {"latitude": 40.7128, "longitude": -74.0060}
            }
            
        except Exception as e:
            return {"error": f"Could not get restaurant details: {str(e)}"}

    async def get_reviews(self, restaurant_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get restaurant reviews from Yelp"""
        
        try:
            # Mock reviews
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
            
        except Exception as e:
            return []

    async def book_reservation(
        self,
        restaurant_name: str,
        date: str,
        time: str,
        party_size: int,
        user_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Book a reservation through Yelp (if available)"""
        
        try:
            # In a real implementation, this would call Yelp's booking API
            # For demo purposes, simulate booking
            booking_result = await self._simulate_booking(restaurant_name, date, time, party_size)
            
            return {
                "status": "success",
                "platform": "yelp",
                "booking_id": f"YP{booking_result['booking_id']}",
                "confirmation_number": booking_result['confirmation_number'],
                "restaurant": restaurant_name,
                "date": date,
                "time": time,
                "party_size": party_size,
                "details": booking_result
            }
            
        except Exception as e:
            return {
                "status": "error",
                "platform": "yelp",
                "error": str(e),
                "restaurant": restaurant_name
            }

    async def _mock_search_results(
        self,
        term: Optional[str],
        location: Optional[str],
        cuisine: Optional[str],
        price_range: Optional[str],
        limit: int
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
            
            # Filter by location
            if location and location.lower() not in restaurant["location"].lower():
                continue
            
            filtered_results.append(restaurant)
        
        # Limit results
        return filtered_results[:limit]

    async def _simulate_booking(
        self,
        restaurant_name: str,
        date: str,
        time: str,
        party_size: int
    ) -> Dict[str, Any]:
        """Simulate booking process"""
        
        import random
        
        # Simulate API call delay
        await asyncio.sleep(1)
        
        # Generate booking details
        booking_id = random.randint(100000, 999999)
        confirmation_number = f"YP{random.randint(1000000, 9999999)}"
        
        return {
            "booking_id": booking_id,
            "confirmation_number": confirmation_number,
            "status": "confirmed",
            "message": f"Reservation confirmed for {restaurant_name} on {date} at {time}",
            "cancellation_policy": "Free cancellation up to 24 hours before",
            "special_instructions": "Please arrive 5 minutes before your reservation time"
        }

    async def get_business_hours(self, restaurant_id: str) -> Dict[str, str]:
        """Get business hours for a restaurant"""
        
        # Mock business hours
        hours = {
            "monday": "11:00 AM - 10:00 PM",
            "tuesday": "11:00 AM - 10:00 PM",
            "wednesday": "11:00 AM - 10:00 PM",
            "thursday": "11:00 AM - 10:00 PM",
            "friday": "11:00 AM - 11:00 PM",
            "saturday": "11:00 AM - 11:00 PM",
            "sunday": "12:00 PM - 9:00 PM"
        }
        
        return hours

    async def get_photos(self, restaurant_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get restaurant photos from Yelp"""
        
        # Mock photos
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

    async def search_nearby(self, latitude: float, longitude: float, radius: int = 1000) -> List[Dict[str, Any]]:
        """Search for restaurants near a location"""
        
        # Mock nearby search results
        nearby_restaurants = [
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
        
        return nearby_restaurants
