import asyncio
import json
from typing import Dict, Any, List, Optional
import requests
import os
from dotenv import load_dotenv

load_dotenv()

class OpenTableIntegration:
    def __init__(self):
        self.api_key = os.getenv("OPENTABLE_API_KEY")
        self.base_url = "https://api.opentable.com/v2"
        self.session = requests.Session()
        
        if self.api_key:
            self.session.headers.update({
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            })

    async def search_availability(
        self,
        restaurant_name: Optional[str] = None,
        date: str = None,
        time: str = None,
        party_size: int = 2,
        location: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search for available reservations on OpenTable"""
        
        try:
            # In a real implementation, this would call OpenTable's API
            # For demo purposes, return mock data
            return await self._mock_search_results(restaurant_name, date, time, party_size)
            
        except Exception as e:
            print(f"Error searching OpenTable: {str(e)}")
            return []

    async def book_reservation(
        self,
        restaurant_name: str,
        date: str,
        time: str,
        party_size: int,
        user_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Book a reservation on OpenTable"""
        
        try:
            # In a real implementation, this would call OpenTable's booking API
            # For demo purposes, simulate booking
            booking_result = await self._simulate_booking(restaurant_name, date, time, party_size)
            
            return {
                "status": "success",
                "platform": "opentable",
                "booking_id": f"OT{booking_result['booking_id']}",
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
                "platform": "opentable",
                "error": str(e),
                "restaurant": restaurant_name
            }

    async def get_restaurant_info(self, restaurant_id: str) -> Dict[str, Any]:
        """Get restaurant information from OpenTable"""
        
        try:
            # Mock restaurant information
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
                }
            }
            
        except Exception as e:
            return {"error": f"Could not get restaurant info: {str(e)}"}

    async def _mock_search_results(
        self,
        restaurant_name: Optional[str],
        date: str,
        time: str,
        party_size: int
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
        
        # Mock restaurants
        mock_restaurants = [
            {
                "name": "Bella Italia",
                "cuisine": "Italian",
                "rating": 4.5,
                "price_range": "$$",
                "location": "Downtown"
            },
            {
                "name": "Trattoria Roma",
                "cuisine": "Italian",
                "rating": 4.3,
                "price_range": "$$",
                "location": "Midtown"
            },
            {
                "name": "Steak House",
                "cuisine": "American",
                "rating": 4.6,
                "price_range": "$$$",
                "location": "Downtown"
            }
        ]
        
        for restaurant in mock_restaurants:
            # Filter by restaurant name if specified
            if restaurant_name and restaurant_name.lower() not in restaurant["name"].lower():
                continue
            
            # Generate availability for each restaurant
            for available_time in available_times[:2]:  # Limit to 2 times per restaurant
                result = {
                    "platform": "opentable",
                    "restaurant": restaurant["name"],
                    "restaurant_id": f"ot_{restaurant['name'].lower().replace(' ', '_')}",
                    "date": date,
                    "time": available_time,
                    "party_size": party_size,
                    "cuisine": restaurant["cuisine"],
                    "rating": restaurant["rating"],
                    "price_range": restaurant["price_range"],
                    "location": restaurant["location"],
                    "available": True,
                    "booking_url": f"https://opentable.com/r/{restaurant['name'].lower().replace(' ', '-')}",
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
        confirmation_number = f"OT{random.randint(1000000, 9999999)}"
        
        return {
            "booking_id": booking_id,
            "confirmation_number": confirmation_number,
            "status": "confirmed",
            "message": f"Reservation confirmed for {restaurant_name} on {date} at {time}",
            "cancellation_policy": "Free cancellation up to 24 hours before",
            "special_instructions": "Please arrive 5 minutes before your reservation time"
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
        """Cancel a reservation on OpenTable"""
        
        try:
            # Simulate cancellation
            await asyncio.sleep(0.5)
            
            return {
                "status": "cancelled",
                "platform": "opentable",
                "booking_id": booking_id,
                "message": "Reservation cancelled successfully",
                "refund_status": "Processing"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "platform": "opentable",
                "booking_id": booking_id,
                "error": str(e)
            }

    async def get_user_bookings(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user's OpenTable bookings"""
        
        # Mock user bookings
        return [
            {
                "booking_id": "OT123456",
                "restaurant": "Bella Italia",
                "date": "2023-12-15",
                "time": "19:30",
                "party_size": 4,
                "status": "confirmed",
                "confirmation_number": "OT7890123"
            }
        ]
