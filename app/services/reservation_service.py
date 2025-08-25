import asyncio
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import requests
import os
from dotenv import load_dotenv

from app.integrations.opentable import OpenTableIntegration
from app.integrations.resy import ResyIntegration
from app.integrations.yelp import YelpIntegration

load_dotenv()

class ReservationService:
    def __init__(self):
        self.opentable = OpenTableIntegration()
        self.resy = ResyIntegration()
        self.yelp = YelpIntegration()
        
        # Mock data for demonstration
        self.mock_restaurants = {
            "Bella Italia": {
                "cuisine": "Italian",
                "location": "Downtown",
                "rating": 4.5,
                "price_range": "$$",
                "platforms": ["opentable", "resy"]
            },
            "Trattoria Roma": {
                "cuisine": "Italian",
                "location": "Midtown",
                "rating": 4.3,
                "price_range": "$$",
                "platforms": ["opentable", "yelp"]
            },
            "Pasta Palace": {
                "cuisine": "Italian",
                "location": "Uptown",
                "rating": 4.7,
                "price_range": "$$$",
                "platforms": ["resy"]
            },
            "Steak House": {
                "cuisine": "American",
                "location": "Downtown",
                "rating": 4.6,
                "price_range": "$$$",
                "platforms": ["opentable", "resy", "yelp"]
            },
            "Sushi Bar": {
                "cuisine": "Japanese",
                "location": "Midtown",
                "rating": 4.4,
                "price_range": "$$",
                "platforms": ["opentable", "yelp"]
            }
        }

    async def search_availability(
        self,
        restaurant_name: Optional[str] = None,
        date: Optional[str] = None,
        time: Optional[str] = None,
        party_size: Optional[int] = None,
        cuisine: Optional[str] = None,
        location: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search for available reservations across all platforms"""
        
        # Parse and validate parameters
        search_date = self._parse_date(date)
        search_time = self._parse_time(time)
        party_size = party_size or 2
        
        # Filter restaurants based on criteria
        matching_restaurants = self._filter_restaurants(
            restaurant_name, cuisine, location
        )
        
        # Search each platform for availability
        all_reservations = []
        
        for restaurant, info in matching_restaurants.items():
            restaurant_reservations = await self._search_restaurant_availability(
                restaurant, info, search_date, search_time, party_size
            )
            all_reservations.extend(restaurant_reservations)
        
        # Sort by relevance (rating, price, time proximity)
        all_reservations.sort(key=lambda x: (
            x.get('rating', 0),
            -len(x.get('price_range', '')),
            abs(self._time_difference(search_time, x.get('time', '')))
        ), reverse=True)
        
        return all_reservations

    async def book_reservation(
        self,
        restaurant_name: str,
        date: str,
        time: str,
        party_size: int,
        platform: Optional[str] = None
    ) -> Dict[str, Any]:
        """Book a reservation on the specified platform"""
        
        # Validate restaurant exists
        if restaurant_name not in self.mock_restaurants:
            raise ValueError(f"Restaurant '{restaurant_name}' not found")
        
        restaurant_info = self.mock_restaurants[restaurant_name]
        
        # Determine platform if not specified
        if not platform:
            platform = restaurant_info['platforms'][0]
        
        # Validate platform is available for this restaurant
        if platform not in restaurant_info['platforms']:
            raise ValueError(f"Platform '{platform}' not available for {restaurant_name}")
        
        # Attempt booking on the specified platform
        try:
            if platform == "opentable":
                booking_result = await self.opentable.book_reservation(
                    restaurant_name, date, time, party_size
                )
            elif platform == "resy":
                booking_result = await self.resy.book_reservation(
                    restaurant_name, date, time, party_size
                )
            elif platform == "yelp":
                booking_result = await self.yelp.book_reservation(
                    restaurant_name, date, time, party_size
                )
            else:
                raise ValueError(f"Unsupported platform: {platform}")
            
            return {
                "status": "success",
                "booking_id": f"BK{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "restaurant": restaurant_name,
                "date": date,
                "time": time,
                "party_size": party_size,
                "platform": platform,
                "confirmation": booking_result
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "restaurant": restaurant_name,
                "platform": platform
            }

    def _filter_restaurants(
        self,
        restaurant_name: Optional[str] = None,
        cuisine: Optional[str] = None,
        location: Optional[str] = None
    ) -> Dict[str, Dict]:
        """Filter restaurants based on search criteria"""
        filtered = {}
        
        for name, info in self.mock_restaurants.items():
            # Filter by restaurant name
            if restaurant_name and restaurant_name.lower() not in name.lower():
                continue
            
            # Filter by cuisine
            if cuisine and cuisine.lower() not in info['cuisine'].lower():
                continue
            
            # Filter by location
            if location and location.lower() not in info['location'].lower():
                continue
            
            filtered[name] = info
        
        return filtered

    async def _search_restaurant_availability(
        self,
        restaurant_name: str,
        restaurant_info: Dict,
        date: datetime,
        time: str,
        party_size: int
    ) -> List[Dict[str, Any]]:
        """Search availability for a specific restaurant across all platforms"""
        reservations = []
        
        # Generate mock availability for demonstration
        base_time = datetime.strptime(time, "%H:%M") if time else datetime.strptime("19:00", "%H:%M")
        
        for platform in restaurant_info['platforms']:
            # Generate 2-4 available times around the requested time
            available_times = self._generate_available_times(base_time, party_size)
            
            for available_time in available_times:
                reservation = {
                    "restaurant": restaurant_name,
                    "platform": platform,
                    "date": date.strftime("%Y-%m-%d"),
                    "time": available_time.strftime("%H:%M"),
                    "party_size": party_size,
                    "rating": restaurant_info['rating'],
                    "price_range": restaurant_info['price_range'],
                    "cuisine": restaurant_info['cuisine'],
                    "location": restaurant_info['location'],
                    "available": True,
                    "booking_url": f"https://{platform}.com/book/{restaurant_name.lower().replace(' ', '-')}",
                    "price_estimate": self._estimate_price(restaurant_info['price_range'], party_size)
                }
                reservations.append(reservation)
        
        return reservations

    def _generate_available_times(self, base_time: datetime, party_size: int) -> List[datetime]:
        """Generate available reservation times around the base time"""
        times = []
        
        # Add times before and after the requested time
        for offset in [-30, -15, 0, 15, 30, 45]:
            time = base_time + timedelta(minutes=offset)
            
            # Only include reasonable dining hours (5 PM to 10 PM)
            if 17 <= time.hour <= 22:
                times.append(time)
        
        # Limit to 3-4 times based on party size
        if party_size <= 4:
            return times[:3]
        else:
            return times[:4]

    def _parse_date(self, date_str: Optional[str]) -> datetime:
        """Parse date string to datetime object"""
        if not date_str:
            # Default to tomorrow
            return datetime.now() + timedelta(days=1)
        
        # Handle various date formats
        date_formats = [
            "%Y-%m-%d",
            "%m/%d/%Y",
            "%d/%m/%Y",
            "%A",  # Day of week
        ]
        
        for fmt in date_formats:
            try:
                if fmt == "%A":
                    # Handle day of week
                    today = datetime.now()
                    target_day = datetime.strptime(date_str, "%A").weekday()
                    days_ahead = target_day - today.weekday()
                    if days_ahead <= 0:
                        days_ahead += 7
                    return today + timedelta(days=days_ahead)
                else:
                    return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        # Default to tomorrow if parsing fails
        return datetime.now() + timedelta(days=1)

    def _parse_time(self, time_str: Optional[str]) -> str:
        """Parse time string to standardized format"""
        if not time_str:
            return "19:00"  # Default to 7 PM
        
        # Handle various time formats
        time_formats = [
            "%H:%M",
            "%I:%M %p",
            "%I %p",
            "%H:%M:%S"
        ]
        
        for fmt in time_formats:
            try:
                parsed_time = datetime.strptime(time_str, fmt)
                return parsed_time.strftime("%H:%M")
            except ValueError:
                continue
        
        return "19:00"

    def _time_difference(self, time1: str, time2: str) -> int:
        """Calculate time difference in minutes"""
        try:
            t1 = datetime.strptime(time1, "%H:%M")
            t2 = datetime.strptime(time2, "%H:%M")
            return abs((t2 - t1).total_seconds() / 60)
        except:
            return 0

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

    async def get_user_bookings(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user's existing bookings"""
        # Mock user bookings
        return [
            {
                "booking_id": "BK20231201120000",
                "restaurant": "Bella Italia",
                "date": "2023-12-15",
                "time": "19:30",
                "party_size": 4,
                "platform": "opentable",
                "status": "confirmed"
            }
        ]

    async def cancel_booking(self, booking_id: str) -> Dict[str, Any]:
        """Cancel a booking"""
        return {
            "status": "cancelled",
            "booking_id": booking_id,
            "message": "Booking cancelled successfully"
        }
