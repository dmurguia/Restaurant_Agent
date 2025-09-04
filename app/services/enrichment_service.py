import asyncio
import json
import re
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import requests
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

class EnrichmentService:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Mock enriched data for demonstration
        self.mock_enriched_data = {
            "Bella Italia": {   
                "basic_info": {
                    "name": "Bella Italia",
                    "cuisine": "Italian",
                    "price_range": "$$",
                    "rating": 4.5,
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
                },
                "reviews": {
                    "yelp": {
                        "rating": 4.5,
                        "review_count": 234,
                        "top_reviews": [
                            {
                                "rating": 5,
                                "text": "Amazing Italian food! The pasta is homemade and the service is excellent.",
                                "date": "2023-11-15",
                                "user": "Sarah M."
                            },
                            {
                                "rating": 4,
                                "text": "Great atmosphere and authentic Italian cuisine. A bit pricey but worth it.",
                                "date": "2023-11-10",
                                "user": "Mike R."
                            }
                        ]
                    },
                    "google": {
                        "rating": 4.4,
                        "review_count": 189,
                        "top_reviews": [
                            {
                                "rating": 5,
                                "text": "Best Italian restaurant in the area. The carbonara is to die for!",
                                "date": "2023-11-12",
                                "user": "Jennifer L."
                            }
                        ]
                    }
                },
                "curated_lists": {
                    "eater": {
                        "mentions": [
                            {
                                "list": "Best Italian Restaurants in Downtown",
                                "position": 3,
                                "description": "Authentic Italian cuisine with a modern twist"
                            }
                        ]
                    },
                    "timeout": {
                        "mentions": [
                            {
                                "list": "Top 10 Date Night Restaurants",
                                "position": 7,
                                "description": "Romantic atmosphere perfect for couples"
                            }
                        ]
                    }
                },
                "awards": [
                    "Best Italian Restaurant 2023 - City Food Awards",
                    "Certificate of Excellence 2023 - TripAdvisor"
                ],
                "features": [
                    "Outdoor seating",
                    "Private dining room",
                    "Wine pairing menu",
                    "Gluten-free options",
                    "Reservations recommended"
                ]
            },
            "Trattoria Roma": {
                "basic_info": {
                    "name": "Trattoria Roma",
                    "cuisine": "Italian",
                    "price_range": "$$",
                    "rating": 4.3,
                    "address": "456 Oak Ave, Midtown",
                    "phone": "(555) 987-6543",
                    "website": "https://trattoriaroma.com",
                    "hours": {
                        "monday": "Closed",
                        "tuesday": "5:00 PM - 10:00 PM",
                        "wednesday": "5:00 PM - 10:00 PM",
                        "thursday": "5:00 PM - 10:00 PM",
                        "friday": "5:00 PM - 11:00 PM",
                        "saturday": "5:00 PM - 11:00 PM",
                        "sunday": "5:00 PM - 9:00 PM"
                    }
                },
                "reviews": {
                    "HJ": {
                        "rating": 4.3,
                        "review_count": 156,
                        "top_reviews": [
                            {
                                "rating": 4,
                                "text": "Traditional Italian trattoria with great pasta dishes.",
                                "date": "2023-11-08",
                                "user": "David K."
                            }
                        ]
                    }
                },
                "curated_lists": {
                    "eater": {
                        "mentions": [
                            {
                                "list": "Hidden Gems: Underrated Italian Spots",
                                "position": 2,
                                "description": "Authentic family-style Italian dining"
                            }
                        ]
                    }
                },
                "features": [
                    "Family-style dining",
                    "BYOB",
                    "Authentic recipes",
                    "Cozy atmosphere"
                ]
            }
        }

    async def enrich_restaurant(self, restaurant_name: str, sources: List[str]) -> Dict[str, Any]:
        """Enrich restaurant information from multiple sources"""
        
        # Check if we have mock data
        if restaurant_name in self.mock_enriched_data:
            base_data = self.mock_enriched_data[restaurant_name]
        else:
            # Start with basic info
            base_data = {
                "basic_info": await self._get_basic_info(restaurant_name),
                "reviews": {},
                "curated_lists": {},
                "awards": [],
                "features": []
            }
        
        # Enrich from each source
        for source in sources:
            try:
                if source == "yelp":
                    base_data["reviews"]["yelp"] = await self._scrape_yelp(restaurant_name)
                elif source == "google":
                    base_data["reviews"]["google"] = await self._scrape_google(restaurant_name)
                elif source == "eater":
                    base_data["curated_lists"]["eater"] = await self._scrape_eater(restaurant_name)
                elif source == "timeout":
                    base_data["curated_lists"]["timeout"] = await self._scrape_timeout(restaurant_name)
            except Exception as e:
                print(f"Error scraping {source} for {restaurant_name}: {str(e)}")
        
        # Add metadata
        base_data["enrichment_metadata"] = {
            "last_updated": datetime.now().isoformat(),
            "sources_checked": sources,
            "total_reviews": self._count_total_reviews(base_data["reviews"]),
            "average_rating": self._calculate_average_rating(base_data["reviews"])
        }
        
        return base_data

    async def _get_basic_info(self, restaurant_name: str) -> Dict[str, Any]:
        """Get basic restaurant information"""
        # In a real implementation, this would query a database or API
        return {
            "name": restaurant_name,
            "cuisine": "Unknown",
            "price_range": "Unknown",
            "rating": 0.0,
            "address": "Unknown",
            "phone": "Unknown",
            "website": "Unknown",
            "hours": {}
        }

    async def _scrape_yelp(self, restaurant_name: str) -> Dict[str, Any]:
        """Get restaurant information from Yelp API"""
        try:
            from app.integrations.yelp import YelpIntegration
            
            yelp = YelpIntegration()
            
            # Search for the restaurant by name
            search_results = await yelp.search_restaurants(term=restaurant_name, limit=5)
            
            if search_results:
                # Get the first (best) match
                best_match = search_results[0]
                
                # Get detailed information including reviews
                details = await yelp.get_restaurant_details(best_match['id'])
                
                return {
                    "rating": details.get('rating', 0.0),
                    "review_count": details.get('review_count', 0),
                    "top_reviews": details.get('reviews', []),
                    "price_range": details.get('price_range'),
                    "hours": details.get('hours', {}),
                    "address": details.get('address'),
                    "phone": details.get('phone'),
                    "yelp_url": details.get('yelp_url'),
                    "photos": details.get('photos', []),
                    "categories": details.get('categories', []),
                    "is_open_now": details.get('is_open_now'),
                    "transactions": details.get('transactions', [])
                }
            else:
                return {"error": f"No Yelp results found for {restaurant_name}"}
                
        except Exception as e:
            return {"error": f"Could not get Yelp data: {str(e)}"}

    async def _scrape_google(self, restaurant_name: str) -> Dict[str, Any]:
        """Scrape restaurant information from Google"""
        try:
            # In a real implementation, you would use Google Places API or scrape Google Maps
            return {
                "rating": 4.1,
                "review_count": 89,
                "top_reviews": [
                    {
                        "rating": 4,
                        "text": f"Nice place, {restaurant_name} has good food",
                        "date": "2023-10-28",
                        "user": "Google User"
                    }
                ]
            }
        except Exception as e:
            return {"error": f"Could not scrape Google: {str(e)}"}

    async def _scrape_eater(self, restaurant_name: str) -> Dict[str, Any]:
        """Scrape restaurant mentions from Eater"""
        try:
            # In a real implementation, you would scrape Eater's website
            return {
                "mentions": [
                    {
                        "list": "Local Restaurant Guide",
                        "position": 5,
                        "description": f"{restaurant_name} mentioned in local guide"
                    }
                ]
            }
        except Exception as e:
            return {"error": f"Could not scrape Eater: {str(e)}"}

    async def _scrape_timeout(self, restaurant_name: str) -> Dict[str, Any]:
        """Scrape restaurant mentions from Timeout"""
        try:
            # In a real implementation, you would scrape Timeout's website
            return {
                "mentions": [
                    {
                        "list": "Best Restaurants",
                        "position": 8,
                        "description": f"{restaurant_name} featured in best restaurants list"
                    }
                ]
            }
        except Exception as e:
            return {"error": f"Could not scrape Timeout: {str(e)}"}

    def _count_total_reviews(self, reviews: Dict[str, Any]) -> int:
        """Count total number of reviews across all sources"""
        total = 0
        for source, data in reviews.items():
            if isinstance(data, dict) and "review_count" in data:
                total += data["review_count"]
        return total

    def _calculate_average_rating(self, reviews: Dict[str, Any]) -> float:
        """Calculate average rating across all sources"""
        ratings = []
        for source, data in reviews.items():
            if isinstance(data, dict) and "rating" in data:
                ratings.append(data["rating"])
        
        if not ratings:
            return 0.0
        
        return sum(ratings) / len(ratings)

    async def search_curated_lists(self, cuisine: Optional[str] = None, location: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search for restaurants in curated lists"""
        
        # Mock curated lists
        curated_lists = [
            {
                "source": "Eater",
                "list_name": "Best Italian Restaurants in Downtown",
                "restaurants": [
                    {"name": "Bella Italia", "position": 1, "description": "Authentic Italian cuisine"},
                    {"name": "Trattoria Roma", "position": 2, "description": "Family-style dining"},
                    {"name": "Pasta Palace", "position": 3, "description": "Upscale Italian dining"}
                ]
            },
            {
                "source": "Timeout",
                "list_name": "Top 10 Date Night Restaurants",
                "restaurants": [
                    {"name": "Bella Italia", "position": 7, "description": "Romantic atmosphere"},
                    {"name": "Steak House", "position": 3, "description": "Premium steaks and wine"}
                ]
            },
            {
                "source": "Eater",
                "list_name": "Hidden Gems: Underrated Italian Spots",
                "restaurants": [
                    {"name": "Trattoria Roma", "position": 1, "description": "Authentic family-style Italian dining"},
                    {"name": "Pasta Palace", "position": 2, "description": "Upscale hidden gem"}
                ]
            }
        ]
        
        # Filter by criteria
        if cuisine:
            curated_lists = [lst for lst in curated_lists if cuisine.lower() in lst["list_name"].lower()]
        
        if location:
            curated_lists = [lst for lst in curated_lists if location.lower() in lst["list_name"].lower()]
        
        return curated_lists

    async def get_restaurant_awards(self, restaurant_name: str) -> List[str]:
        """Get awards and recognitions for a restaurant"""
        
        # Mock awards data
        awards_data = {
            "Bella Italia": [
                "Best Italian Restaurant 2023 - City Food Awards",
                "Certificate of Excellence 2023 - TripAdvisor",
                "Top 10 Italian Restaurants - Local Magazine"
            ],
            "Pasta Palace": [
                "Fine Dining Award 2023 - Gourmet Society",
                "Best Pasta Dishes - Food Critics Choice"
            ]
        }
        
        return awards_data.get(restaurant_name, [])

    async def get_restaurant_features(self, restaurant_name: str) -> List[str]:
        """Get special features and amenities for a restaurant"""
        
        # Mock features data
        features_data = {
            "Bella Italia": [
                "Outdoor seating",
                "Private dining room",
                "Wine pairing menu",
                "Gluten-free options",
                "Reservations recommended"
            ],
            "Trattoria Roma": [
                "Family-style dining",
                "BYOB",
                "Authentic recipes",
                "Cozy atmosphere"
            ],
            "Pasta Palace": [
                "Fine dining",
                "Sommelier service",
                "Chef's tasting menu",
                "Valet parking",
                "Business casual dress code"
            ]
        }
        
        return features_data.get(restaurant_name, [])

    async def compare_restaurants(self, restaurant_names: List[str]) -> Dict[str, Any]:
        """Compare multiple restaurants based on enriched data"""
        
        comparison = {
            "restaurants": {},
            "summary": {
                "highest_rated": None,
                "most_reviewed": None,
                "best_value": None,
                "most_awarded": None
            }
        }
        
        # Get enriched data for each restaurant
        for restaurant in restaurant_names:
            enriched_data = await self.enrich_restaurant(restaurant, ["yelp", "google", "eater"])
            comparison["restaurants"][restaurant] = enriched_data
        
        # Calculate summary statistics
        ratings = []
        review_counts = []
        awards_counts = []
        
        for restaurant, data in comparison["restaurants"].items():
            avg_rating = data.get("enrichment_metadata", {}).get("average_rating", 0)
            total_reviews = data.get("enrichment_metadata", {}).get("total_reviews", 0)
            awards_count = len(data.get("awards", []))
            
            ratings.append((restaurant, avg_rating))
            review_counts.append((restaurant, total_reviews))
            awards_counts.append((restaurant, awards_count))
        
        # Find best in each category
        if ratings:
            comparison["summary"]["highest_rated"] = max(ratings, key=lambda x: x[1])[0]
        
        if review_counts:
            comparison["summary"]["most_reviewed"] = max(review_counts, key=lambda x: x[1])[0]
        
        if awards_counts:
            comparison["summary"]["most_awarded"] = max(awards_counts, key=lambda x: x[1])[0]
        
        return comparison
