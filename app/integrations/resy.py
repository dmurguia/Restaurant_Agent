import asyncio
import json
import logging
from typing import Dict, Any, List, Optional
import requests
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("agent_service")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

class ResyIntegration:
    def __init__(self):
        self.api_key = os.getenv("RESY_API_KEY")
        self.auth_token = os.getenv("RESY_AUTH_TOKEN")
        self.universal_auth = os.getenv("RESY_UNIVERSAL_AUTH")
        self.base_url = "https://api.resy.com"
        self.session = requests.Session()
        
        # Set up headers based on the sample curl request
        self.session.headers.update({
            'accept': 'application/json, text/plain, */*',
            'accept-language': 'en-US,en;q=0.9',
            'authorization': f'ResyAPI api_key="{self.api_key}"' if self.api_key else None,
            'cache-control': 'no-cache',
            'content-type': 'application/json',
            'origin': 'https://resy.com',
            'referer': 'https://resy.com/',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-site',
            'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36',
            'x-origin': 'https://resy.com'
        })
        
        # Add auth headers if available
        if self.auth_token:
            self.session.headers['x-resy-auth-token'] = self.auth_token
        if self.universal_auth:
            self.session.headers['x-resy-universal-auth'] = self.universal_auth

    async def search_availability(
        self,
        restaurant_name: Optional[str] = None,
        date: str = None,
        time: str = None,
        party_size: int = 2,
        location: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        radius: int = 32200  # Default radius in meters (about 20 miles)
    ) -> List[Dict[str, Any]]:
        """Search for available reservations on Resy"""
        
        try:
            # Default to San Francisco coordinates if not provided
            if latitude is None:
                latitude = 37.7577
            if longitude is None:
                longitude = -122.4376
                
            # Default to tomorrow if no date provided
            if not date:
                from datetime import datetime, timedelta
                date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
            
            # Construct the request payload based on the sample curl
            payload = {
                "availability": True,
                "page": 1,
                "per_page": 20,
                "slot_filter": {
                    "day": date,
                    "party_size": party_size
                },
                "types": ["venue"],
                "order_by": "availability",
                "geo": {
                    "latitude": latitude,
                    "longitude": longitude,
                    "radius": radius
                },
                "query": restaurant_name if restaurant_name else ""
            }
            
            # Make the API request
            url = f"{self.base_url}/3/venuesearch/search"
            response = self.session.post(url, json=payload)
            logger.info(f"Resy search request payload: {json.dumps(payload)}")
            if response.status_code == 200:
                data = response.json()
                return self._format_search_results(data, date, party_size)
            else:
                logger.error(f"Resy API error: {response.status_code} - {response.text}")
                # Fall back to mock data if API fails
                return await self._mock_search_results(restaurant_name, date, time, party_size)
        
        except Exception as e:
            logger.error(f"Error searching Resy: {str(e)}")
            # Fall back to mock data if there's an exception
            return await self._mock_search_results(restaurant_name, date, time, party_size)

    async def book_reservation(
        self,
        restaurant_name: str,
        date: str,
        time: str,
        party_size: int,
        user_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Book a reservation on Resy"""
        
        try:
            # In a real implementation, this would call Resy's booking API
            # For demo purposes, simulate booking
            booking_result = await self._simulate_booking(restaurant_name, date, time, party_size)
            
            return {
                "status": "success",
                "platform": "resy",
                "booking_id": f"RS{booking_result['booking_id']}",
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
                "platform": "resy",
                "error": str(e),
                "restaurant": restaurant_name
            }

    async def get_restaurant_info(self, restaurant_id: str) -> Dict[str, Any]:
        """Get restaurant information from Resy"""
        
        try:
            # Mock restaurant information
            return {
                "id": restaurant_id,
                "name": "Pasta Palace",
                "cuisine": "Italian",
                "price_range": "$$$",
                "rating": 4.7,
                "review_count": 189,
                "address": "789 Luxury Ave, Uptown",
                "phone": "(555) 456-7890",
                "website": "https://pastapalace.com",
                "hours": {
                    "monday": "Closed",
                    "tuesday": "5:00 PM - 11:00 PM",
                    "wednesday": "5:00 PM - 11:00 PM",
                    "thursday": "5:00 PM - 11:00 PM",
                    "friday": "5:00 PM - 12:00 AM",
                    "saturday": "5:00 PM - 12:00 AM",
                    "sunday": "5:00 PM - 10:00 PM"
                }
            }
            
        except Exception as e:
            return {"error": f"Could not get restaurant info: {str(e)}"}

    def _format_search_results(self, data: Dict[str, Any], date: str, party_size: int) -> List[Dict[str, Any]]:
        """Format Resy API response into standardized format"""
        results = []
        
        if 'results' not in data:
            return results
            
        venues = data.get('results', {}).get('venues', [])
        
        for venue in venues:
            # Extract venue information
            venue_id = venue.get('id', {}).get('resy')
            name = venue.get('name', 'Unknown Restaurant')
            location_name = venue.get('location', {}).get('name', '')
            cuisine = venue.get('cuisine', {}).get('name', 'Unknown')
            rating = venue.get('rating', 0)
            
            # Get availability slots
            slots = venue.get('slots', [])
            
            if slots:
                for slot in slots:
                    result = {
                        "platform": "resy",
                        "restaurant": name,
                        "restaurant_id": venue_id,
                        "date": date,
                        "time": slot.get('date', {}).get('start', ''),
                        "party_size": party_size,
                        "cuisine": cuisine,
                        "rating": rating,
                        "price_range": self._get_price_range(venue),
                        "location": location_name,
                        "available": True,
                        "booking_url": f"https://resy.com/venues/{venue_id}",
                        "slot_id": slot.get('config', {}).get('id'),
                        "venue_data": venue  # Store full venue data for booking
                    }
                    results.append(result)
            else:
                # Include venue even if no slots available
                result = {
                    "platform": "resy",
                    "restaurant": name,
                    "restaurant_id": venue_id,
                    "date": date,
                    "time": None,
                    "party_size": party_size,
                    "cuisine": cuisine,
                    "rating": rating,
                    "price_range": self._get_price_range(venue),
                    "location": location_name,
                    "available": False,
                    "booking_url": f"https://resy.com/venues/{venue_id}",
                    "venue_data": venue
                }
                results.append(result)
                
        return results

    def _get_price_range(self, venue: Dict[str, Any]) -> str:
        """Extract price range from venue data"""
        price_range = venue.get('price_range')
        if price_range:
            return '$' * price_range
        return '$$'  # Default

    async def _mock_search_results(
        self,
        restaurant_name: Optional[str],
        date: str,
        time: str,
        party_size: int,
        location: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Generate mock search results for demonstration"""
        
        import random
        from datetime import datetime, timedelta
        
        # Parse date and time
        if not date:
            date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        if not time:
            time = "19:00"
        
        # Generate available times around the requested time
        base_time = datetime.strptime(time, "%H:%M")
        available_times = []
        
        for offset in [-30, -15, 0, 15, 30]:
            new_time = base_time + timedelta(minutes=offset)
            if 17 <= new_time.hour <= 22:  # Only reasonable dining hours
                available_times.append(new_time.strftime("%H:%M"))
        
        results = []
        
        # Mock restaurants by location (Resy typically has more upscale restaurants)
        mock_restaurants = {
            "san francisco": [
                {
                    "name": "Atelier Crenn",
                    "cuisine": "French",
                    "rating": 4.9,
                    "price_range": "$$$$",
                    "location": "Pacific Heights"
                },
                {
                    "name": "Benu",
                    "cuisine": "Contemporary American",
                    "rating": 4.8,
                    "price_range": "$$$$",
                    "location": "SoMa"
                },
                {
                    "name": "Saison",
                    "cuisine": "Contemporary American",
                    "rating": 4.7,
                    "price_range": "$$$$",
                    "location": "SoMa"
                },
                {
                    "name": "Acquerello",
                    "cuisine": "Italian",
                    "rating": 4.6,
                    "price_range": "$$$",
                    "location": "Nob Hill"
                },
                {
                    "name": "Spruce",
                    "cuisine": "New American",
                    "rating": 4.5,
                    "price_range": "$$$",
                    "location": "Presidio Heights"
                }
            ],
            "new york": [
                {
                    "name": "Pasta Palace",
                    "cuisine": "Italian",
                    "rating": 4.7,
                    "price_range": "$$$",
                    "location": "Uptown"
                },
                {
                    "name": "Bella Italia",
                    "cuisine": "Italian",
                    "rating": 4.5,
                    "price_range": "$$",
                    "location": "Downtown"
                },
                {
                    "name": "Steak House",
                    "cuisine": "American",
                    "rating": 4.6,
                    "price_range": "$$$",
                    "location": "Downtown"
                }
            ],
            "default": [
                {
                    "name": "Upscale Bistro",
                    "cuisine": "New American",
                    "rating": 4.4,
                    "price_range": "$$$",
                    "location": "Downtown"
                }
            ]
        }
        
        # Determine which restaurant list to use based on location
        location_key = "default"
        if location:
            location_lower = location.lower()
            if "san francisco" in location_lower or "sf" in location_lower:
                location_key = "san francisco"
            elif "new york" in location_lower or "nyc" in location_lower:
                location_key = "new york"
        
        restaurants_to_use = mock_restaurants[location_key]
        
        for restaurant in restaurants_to_use:
            # Filter by restaurant name if specified
            if restaurant_name and restaurant_name.lower() not in restaurant["name"].lower():
                continue
            
            # Generate availability for each restaurant
            for available_time in available_times[:2]:  # Limit to 2 times per restaurant
                result = {
                    "platform": "resy",
                    "restaurant": restaurant["name"],
                    "restaurant_id": f"rs_{restaurant['name'].lower().replace(' ', '_')}",
                    "date": date,
                    "time": available_time,
                    "party_size": party_size,
                    "cuisine": restaurant["cuisine"],
                    "rating": restaurant["rating"],
                    "price_range": restaurant["price_range"],
                    "location": restaurant["location"],
                    "available": True,
                    "booking_url": f"https://resy.com/cities/sf/{restaurant['name'].lower().replace(' ', '-')}" if location_key == "san francisco" else f"https://resy.com/cities/nyc/{restaurant['name'].lower().replace(' ', '-')}",
                    "price_estimate": self._estimate_price(restaurant["price_range"], party_size)
                }
                results.append(result)
        
        return results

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
        confirmation_number = f"RS{random.randint(1000000, 9999999)}"
        
        return {
            "booking_id": booking_id,
            "confirmation_number": confirmation_number,
            "status": "confirmed",
            "message": f"Reservation confirmed for {restaurant_name} on {date} at {time}",
            "cancellation_policy": "Free cancellation up to 48 hours before",
            "special_instructions": "Please arrive 10 minutes before your reservation time",
            "dress_code": "Business casual"
        }

    def _estimate_price(self, price_range: str, party_size: int) -> str:
        """Estimate total price based on price range and party size"""
        base_prices = {
            "$": 15,
            "$$": 25,
            "$$$": 45,
            "$$$$": 75
        }
        
        base_price = base_prices.get(price_range, 25)
        total = base_price * party_size
        
        if total < 50:
            return f"${total-10}-${total+10}"
        elif total < 100:
            return f"${total-15}-${total+15}"
        else:
            return f"${total-25}-${total+25}"

    async def cancel_reservation(self, booking_id: str) -> Dict[str, Any]:
        """Cancel a reservation on Resy"""
        
        try:
            # Simulate cancellation
            await asyncio.sleep(0.5)
            
            return {
                "status": "cancelled",
                "platform": "resy",
                "booking_id": booking_id,
                "message": "Reservation cancelled successfully",
                "refund_status": "Processing"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "platform": "resy",
                "booking_id": booking_id,
                "error": str(e)
            }

    async def get_user_bookings(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user's Resy bookings"""
        
        # Mock user bookings
        return [
            {
                "booking_id": "RS789012",
                "restaurant": "Pasta Palace",
                "date": "2023-12-20",
                "time": "20:00",
                "party_size": 2,
                "status": "confirmed",
                "confirmation_number": "RS4567890"
            }
        ]
