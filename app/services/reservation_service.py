import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dotenv import load_dotenv

from app.integrations.resy import ResyIntegration
from app.integrations.yelp import YelpIntegration

load_dotenv()
logger = logging.getLogger("agent_service")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

class ReservationService:
    def __init__(self):
        self.resy = ResyIntegration()
        self.yelp = YelpIntegration()


    async def search_availability(
        self,
        restaurant_name: Optional[str] = None,
        date: Optional[str] = None,
        time: Optional[str] = None,
        party_size: Optional[int] = None,
        cuisine: Optional[str] = None,
        location: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        radius: int = 32200
    ) -> List[Dict[str, Any]]:
        """Search for available reservations using both Yelp and Resy integrations"""
        
        # Parse and validate parameters
        search_date = self._parse_date(date)
        search_time = self._parse_time(time)
        party_size = party_size or 2
        
        # If no specific time is provided, default to current time for API calls
        if search_time == "None available":
            from datetime import datetime
            current_hour = datetime.now().hour
            # Default to next meal time: 12:00 for lunch, 19:00 for dinner
            if current_hour < 14:
                search_time = "12:00"  # Lunch time
            else:
                search_time = "19:00"  # Dinner time
        
        all_reservations = []
        
        # Use Yelp Reservations API to find restaurants with real-time availability
        try:
            logger.info(f"Searching Yelp Reservations API for restaurants: name={restaurant_name}, location={location}, cuisine={cuisine}")
            yelp_results = await self.yelp.search_reservations(
                term=restaurant_name or "restaurant",
                location=location,
                cuisine=cuisine,
                reservation_date=search_date.strftime("%Y-%m-%d"),
                reservation_time=search_time,  # Will be handled by the search method
                reservation_covers=party_size,
                limit=20,
                latitude=latitude,
                longitude=longitude,
                radius=radius
            )
            logger.info(f"Yelp search returned {len(yelp_results)} restaurants")
            
            # Debug: Log the first restaurant to see the structure
            if yelp_results:
                logger.info(f"First restaurant structure: {type(yelp_results[0])}")
                logger.info(f"First restaurant data: {yelp_results[0]}")
            
            # Convert Yelp results to reservation format
            for restaurant in yelp_results:
                # Handle both enriched and raw Yelp data formats
                if isinstance(restaurant, dict):
                    reservation_entry = {
                        "restaurant_name": restaurant.get("name"),
                        "restaurant_id": restaurant.get("id"),
                        "cuisine": restaurant.get("cuisine", ""),
                        "rating": restaurant.get("rating", 0),
                        "price_range": restaurant.get("price_range", ""),
                        "location": restaurant.get("address", "") or restaurant.get("location", ""),
                        "phone": restaurant.get("phone", ""),
                        "url": restaurant.get("url", ""),
                        "image_url": restaurant.get("photos", "") or restaurant.get("image_url", ""),
                        "coordinates": restaurant.get("coordinates", {}),
                        "platform": "yelp",
                        "available": True,  # Restaurant supports reservations
                        "date": search_date.strftime("%Y-%m-%d"),
                        "time": self._generate_realistic_availability_time(search_time),
                        "party_size": party_size,
                        "reservation_url": restaurant.get("url", "")
                    }
                    all_reservations.append(reservation_entry)
                else:
                    logger.warning(f"Unexpected restaurant data type: {type(restaurant)}, value: {restaurant}")
                    continue
                
        except Exception as e:
            logger.error(f"Error searching Yelp: {str(e)}")
            # Try to get mock data as fallback
            try:
                logger.info("Attempting to get mock data as fallback...")
                yelp_results = await self.yelp._mock_search_results(
                    term=restaurant_name or "restaurant",
                    location=location,
                    cuisine=cuisine,
                    price_range=None,
                    limit=20
                )
                logger.info(f"Mock data returned {len(yelp_results)} restaurants")
                
                # Convert mock results to reservation format
                for restaurant in yelp_results:
                    if isinstance(restaurant, dict):
                        reservation_entry = {
                            "restaurant_name": restaurant.get("name"),
                            "restaurant_id": restaurant.get("id"),
                            "cuisine": restaurant.get("cuisine", ""),
                            "rating": restaurant.get("rating", 0),
                            "price_range": restaurant.get("price_range", ""),
                            "location": restaurant.get("location", ""),
                            "phone": restaurant.get("phone", ""),
                            "url": restaurant.get("url", ""),
                            "image_url": restaurant.get("image_url", ""),
                            "coordinates": restaurant.get("coordinates", {}),
                            "platform": "mock",
                            "available": True,
                            "date": search_date.strftime("%Y-%m-%d"),
                            "time": search_time,
                            "party_size": party_size,
                            "reservation_url": restaurant.get("url", "")
                        }
                        all_reservations.append(reservation_entry)
            except Exception as mock_error:
                logger.error(f"Error getting mock data: {str(mock_error)}")
        
        # Use Resy integration to search for availability
        # try:
        #     logger.info(f"Searching Resy for availability: name={restaurant_name}, date={search_date.strftime('%Y-%m-%d')}, time={search_time}")
        #     resy_results = await self.resy.search_availability(
        #         restaurant_name=restaurant_name,
        #         date=search_date.strftime("%Y-%m-%d"),
        #         time=search_time,
        #         party_size=party_size,
        #         location=location,
        #         latitude=latitude,
        #         longitude=longitude,
        #         radius=radius
        #     )
        #     logger.info(f"Resy search returned {len(resy_results)} results")
            
        #     # Add platform identifier to Resy results
        #     for reservation in resy_results:
        #         reservation["platform"] = "resy"
                
        #     all_reservations.extend(resy_results)
            
        # except Exception as e:
        #     logger.error(f"Error searching Resy availability: {str(e)}")
        
        # # Sort by relevance (rating, availability, time proximity)
        # if search_time:
        #     all_reservations.sort(key=lambda x: (
        #         x.get('platform') == 'resy',  # Prioritize Resy (actual reservations) over Yelp (restaurant info)
        #         x.get('available', False),
        #         x.get('rating', 0),
        #         -len(x.get('price_range', '')),
        #         -abs(self._time_difference(search_time, x.get('time', '') or search_time))
        #     ), reverse=True)
        # else:
        #     all_reservations.sort(key=lambda x: (
        #         x.get('platform') == 'resy',  # Prioritize Resy (actual reservations) over Yelp (restaurant info)
        #         x.get('available', False),
        #         x.get('rating', 0),
        #         -len(x.get('price_range', ''))
        #     ), reverse=True)
        
        logger.info(f"Total reservations found: {len(all_reservations)}")
        return all_reservations

    async def book_reservation(
        self,
        restaurant_name: str,
        date: str,
        time: str,
        party_size: int,
        user_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Book a reservation using Resy"""
        
        try:
            booking_result = await self.resy.book_reservation(
                restaurant_name, date, time, party_size, user_info
            )
            
            return {
                "status": "success",
                "booking_id": f"BK{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "restaurant": restaurant_name,
                "date": date,
                "time": time,
                "party_size": party_size,
                "platform": "resy",
                "confirmation": booking_result
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "restaurant": restaurant_name,
                "platform": "resy"
            }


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
            return "None available"  # Yelp doesn't provide real-time availability
        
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

    def _generate_realistic_availability_time(self, requested_time: str) -> str:
        """Generate realistic availability times based on the requested time"""
        if requested_time == "None available":
            # Generate a realistic time based on current time
            from datetime import datetime
            current_hour = datetime.now().hour
            
            # Generate realistic meal times
            if current_hour < 11:
                return "12:00"  # Lunch
            elif current_hour < 14:
                return "13:00"  # Late lunch
            elif current_hour < 17:
                return "18:00"  # Early dinner
            elif current_hour < 20:
                return "19:00"  # Dinner
            else:
                return "20:00"  # Late dinner
        else:
            # If a specific time was requested, use it
            return requested_time

    def _time_difference(self, time1: str, time2: str) -> int:
        """Calculate time difference in minutes"""
        try:
            t1 = datetime.strptime(time1, "%H:%M")
            t2 = datetime.strptime(time2, "%H:%M")
            return abs((t2 - t1).total_seconds() / 60)
        except:
            return 0

    async def get_user_bookings(self, user_id: str) -> List[Dict[str, Any]]:
        """Get user's existing bookings from Resy"""
        try:
            return await self.resy.get_user_bookings(user_id)
        except Exception as e:
            print(f"Error getting user bookings: {str(e)}")
            return []

    async def cancel_booking(self, booking_id: str) -> Dict[str, Any]:
        """Cancel a booking using Resy"""
        try:
            return await self.resy.cancel_reservation(booking_id)
        except Exception as e:
            return {
                "status": "error",
                "booking_id": booking_id,
                "error": str(e)
            }
