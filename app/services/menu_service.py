import asyncio
import json
import re
import logging
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("menu_service")

class MenuService:
    def __init__(self):
        # Mock menu data for demonstration
        self.mock_menus = {
            "Bella Italia": {
                "appetizers": [
                    {"name": "Bruschetta", "description": "Toasted bread with tomatoes, garlic, and basil", "price": "$8"},
                    {"name": "Calamari", "description": "Crispy fried squid with marinara sauce", "price": "$12"},
                    {"name": "Caprese Salad", "description": "Fresh mozzarella, tomatoes, and basil", "price": "$10"}
                ],
                "pasta": [
                    {"name": "Spaghetti Carbonara", "description": "Pasta with eggs, cheese, pancetta, and black pepper", "price": "$18"},
                    {"name": "Fettuccine Alfredo", "description": "Pasta with creamy parmesan sauce", "price": "$16"},
                    {"name": "Penne Arrabbiata", "description": "Pasta with spicy tomato sauce", "price": "$17"},
                    {"name": "Lasagna", "description": "Layered pasta with meat sauce and cheese", "price": "$20"}
                ],
                "main_courses": [
                    {"name": "Chicken Parmesan", "description": "Breaded chicken with marinara and mozzarella", "price": "$22"},
                    {"name": "Veal Marsala", "description": "Veal with marsala wine sauce and mushrooms", "price": "$28"},
                    {"name": "Grilled Salmon", "description": "Fresh salmon with lemon butter sauce", "price": "$26"}
                ],
                "desserts": [
                    {"name": "Tiramisu", "description": "Classic Italian coffee-flavored dessert", "price": "$8"},
                    {"name": "Cannoli", "description": "Crispy shells filled with sweet ricotta", "price": "$7"}
                ]
            },
            "Caesars": {
                "appetizers": [
                    {"name": "Caesar Salad", "description": "Classic Caesar salad with romaine lettuce, parmesan, and croutons", "price": "$12"},
                    {"name": "Bruschetta", "description": "Toasted bread with tomatoes, garlic, and basil", "price": "$9"},
                    {"name": "Calamari", "description": "Crispy fried squid with marinara sauce", "price": "$14"}
                ],
                "main_courses": [
                    {"name": "Chicken Caesar", "description": "Grilled chicken breast with Caesar salad", "price": "$24"},
                    {"name": "Shrimp Scampi", "description": "Shrimp sautéed in garlic butter with white wine", "price": "$28"},
                    {"name": "Beef Tenderloin", "description": "8oz tenderloin with roasted vegetables", "price": "$32"},
                    {"name": "Pasta Primavera", "description": "Fresh vegetables with linguine in light cream sauce", "price": "$22"}
                ],
                "desserts": [
                    {"name": "Tiramisu", "description": "Classic Italian coffee-flavored dessert", "price": "$10"},
                    {"name": "Chocolate Lava Cake", "description": "Warm chocolate cake with molten center", "price": "$12"}
                ]
            },
            "Trattoria Roma": {
                "appetizers": [
                    {"name": "Antipasto Platter", "description": "Assorted Italian meats and cheeses", "price": "$15"},
                    {"name": "Mozzarella Sticks", "description": "Breaded mozzarella with marinara", "price": "$9"},
                    {"name": "Garlic Bread", "description": "Toasted bread with garlic butter", "price": "$6"}
                ],
                "pasta": [
                    {"name": "Spaghetti alla Carbonara", "description": "Traditional carbonara with guanciale", "price": "$19"},
                    {"name": "Fettuccine con Burro", "description": "Pasta with butter and parmesan", "price": "$17"},
                    {"name": "Penne all'Arrabbiata", "description": "Spicy penne with tomato sauce", "price": "$18"},
                    {"name": "Ravioli di Ricotta", "description": "Homemade ricotta ravioli", "price": "$21"}
                ],
                "main_courses": [
                    {"name": "Pollo alla Milanese", "description": "Breaded chicken cutlet with arugula", "price": "$24"},
                    {"name": "Bistecca alla Fiorentina", "description": "Grilled T-bone steak", "price": "$35"},
                    {"name": "Branzino", "description": "Whole grilled sea bass", "price": "$32"}
                ],
                "desserts": [
                    {"name": "Panna Cotta", "description": "Silky vanilla custard", "price": "$9"},
                    {"name": "Gelato", "description": "House-made Italian ice cream", "price": "$6"}
                ]
            },
            "Pasta Palace": {
                "appetizers": [
                    {"name": "Burrata", "description": "Fresh burrata with olive oil and sea salt", "price": "$14"},
                    {"name": "Prosciutto e Melone", "description": "Prosciutto with fresh cantaloupe", "price": "$16"},
                    {"name": "Carpaccio", "description": "Thinly sliced beef with arugula and parmesan", "price": "$18"}
                ],
                "pasta": [
                    {"name": "Truffle Tagliatelle", "description": "Fresh tagliatelle with black truffle", "price": "$32"},
                    {"name": "Lobster Ravioli", "description": "Homemade ravioli with lobster filling", "price": "$38"},
                    {"name": "Wild Mushroom Risotto", "description": "Creamy risotto with wild mushrooms", "price": "$28"}
                ],
                "main_courses": [
                    {"name": "Wagyu Beef Tenderloin", "description": "Premium wagyu with red wine reduction", "price": "$65"},
                    {"name": "Dover Sole", "description": "Whole dover sole with lemon caper sauce", "price": "$42"},
                    {"name": "Rack of Lamb", "description": "Herb-crusted lamb with mint sauce", "price": "$48"}
                ],
                "desserts": [
                    {"name": "Chocolate Soufflé", "description": "Warm chocolate soufflé with vanilla ice cream", "price": "$12"},
                    {"name": "Crème Brûlée", "description": "Classic vanilla crème brûlée", "price": "$10"}
                ]
            }
        }
        
        # Known San Francisco restaurant websites with menus
        self.sf_restaurants = {
            "pho": [
                {
                    "name": "Pho 2000",
                    "website": "https://pho2000sf.com",
                    "location": "Tenderloin",
                    "cuisine": "Vietnamese"
                },
                {
                    "name": "Pho Tan Hoa",
                    "website": "https://photanhoa.com",
                    "location": "Tenderloin",
                    "cuisine": "Vietnamese"
                },
                {
                    "name": "Pho Huynh Hiep 2",
                    "website": "https://phohuynhhiep2.com",
                    "location": "Tenderloin",
                    "cuisine": "Vietnamese"
                }
            ],
            "italian": [
                {
                    "name": "Delfina",
                    "website": "https://delfinasf.com",
                    "location": "Mission District",
                    "cuisine": "Italian"
                },
                {
                    "name": "Cotogna",
                    "website": "https://cotognasf.com",
                    "location": "Financial District",
                    "cuisine": "Italian"
                }
            ],
            "chinese": [
                {
                    "name": "Harborview Restaurant",
                    "website": "https://harborviewsf.com",
                    "location": "Embarcadero",
                    "cuisine": "Chinese"
                },
                {
                    "name": "R&G Lounge",
                    "website": "https://rnglounge.com",
                    "location": "Chinatown",
                    "cuisine": "Chinese"
                }
            ]
        }
        
        # New York restaurants to demonstrate multi-city flexibility
        self.ny_restaurants = {
            "italian": [
                {
                    "name": "Carbone",
                    "website": "https://carbonenewyork.com",
                    "location": "Greenwich Village",
                    "cuisine": "Italian"
                },
                {
                    "name": "L'Artusi",
                    "website": "https://lartusi.com",
                    "location": "West Village",
                    "cuisine": "Italian"
                }
            ],
            "japanese": [
                {
                    "name": "Sushi Nakazawa",
                    "website": "https://sushinakazawa.com",
                    "location": "West Village",
                    "cuisine": "Japanese"
                },
                {
                    "name": "Ippudo",
                    "website": "https://ippudo.com",
                    "location": "East Village",
                    "cuisine": "Japanese"
                }
            ],
            "pizza": [
                {
                    "name": "Lucali",
                    "website": "https://lucali.com",
                    "location": "Carroll Gardens",
                    "cuisine": "Pizza"
                }
            ]
        }
        
        # Combined restaurant database
        self.all_restaurants = {
            "san francisco": self.sf_restaurants,
            "new york": self.ny_restaurants
        }

    async def search_menus(
        self,
        cuisine: Optional[str] = None,
        location: Optional[str] = None,
        restaurant_name: Optional[str] = None,
        city: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search for restaurant menus based on criteria"""
        
        try:
            results = []
            
            # If specific restaurant name is provided
            if restaurant_name:
                return await self._search_by_restaurant_name(restaurant_name)
            
            # Determine which city to search
            if city:
                city_lower = city.lower()
                if city_lower in self.all_restaurants:
                    city_restaurants = self.all_restaurants[city_lower]
                else:
                    # Default to San Francisco if city not found
                    city_restaurants = self.sf_restaurants
            else:
                # Default to San Francisco if no city specified
                city_restaurants = self.sf_restaurants
            
            # If cuisine is specified, try Yelp API first, then fall back to mock data
            if cuisine:
                print(f"🔍 Searching Yelp first for '{cuisine}' restaurants...")
                yelp_results = await self._search_yelp_for_cuisine(cuisine, location, city)
                
                if yelp_results:
                    print(f"✅ Found {len(yelp_results)} restaurants from Yelp")
                    return yelp_results
                else:
                    print(f"⚠️ No Yelp results for '{cuisine}', falling back to mock data...")
                    # Fall back to mock data
                    cuisine_lower = cuisine.lower()
                    if "pho" in cuisine_lower or "vietnamese" in cuisine_lower:
                        restaurants = city_restaurants.get("pho", [])
                    elif "italian" in cuisine_lower:
                        restaurants = city_restaurants.get("italian", [])
                    elif "chinese" in cuisine_lower:
                        restaurants = city_restaurants.get("chinese", [])
                    elif "japanese" in cuisine_lower:
                        restaurants = city_restaurants.get("japanese", [])
                    elif "pizza" in cuisine_lower:
                        restaurants = city_restaurants.get("pizza", [])
                    else:
                        restaurants = []
            else:
                # Return all restaurants in the city
                restaurants = []
                for cat_restaurants in city_restaurants.values():
                    restaurants.extend(cat_restaurants)
            
            # Generate menu data for each restaurant
            for restaurant in restaurants:
                try:
                    menu_data = self._generate_mock_menu(restaurant)
                    if menu_data:
                        # Add city information to the menu data
                        menu_data["city"] = city or "san francisco"
                        results.append(menu_data)
                except Exception as e:
                    logger.error(f"Error generating menu for {restaurant['name']}: {e}")
                    continue
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching menus: {e}")
            return []

    async def _search_by_restaurant_name(self, restaurant_name: str) -> List[Dict[str, Any]]:
        """Search for a specific restaurant by name across all cities"""
        
        restaurant_name_lower = restaurant_name.lower()
        results = []
        
        # Search across all cities
        for city, city_restaurants in self.all_restaurants.items():
            for category, restaurants in city_restaurants.items():
                for restaurant in restaurants:
                    if restaurant_name_lower in restaurant["name"].lower():
                        try:
                            menu_data = self._generate_mock_menu(restaurant)
                            if menu_data:
                                menu_data["city"] = city
                                results.append(menu_data)
                        except Exception as e:
                            logger.error(f"Error generating menu for {restaurant['name']}: {e}")
                            continue
        
        return results

    def _generate_mock_menu(self, restaurant: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate mock menu data when real data is unavailable"""
        
        return {
            "restaurant": restaurant["name"],
            "cuisine": restaurant["cuisine"],
            "location": restaurant["location"],
            "website": restaurant["website"],
            "categories": self._generate_mock_categories(restaurant["cuisine"]),
            "extraction_method": "mock_data"
        }

    def _generate_mock_categories(self, cuisine: str) -> List[Dict[str, Any]]:
        """Generate realistic mock menu categories based on cuisine"""
        
        if "vietnamese" in cuisine.lower() or "pho" in cuisine.lower():
            return [
                {
                    "name": "Pho",
                    "items": [
                        {"name": "Pho Tai (Rare Beef)", "description": "Rice noodles with rare beef in beef broth", "price": "$12.95", "dietary": ["GF"]},
                        {"name": "Pho Ga (Chicken)", "description": "Rice noodles with chicken in chicken broth", "price": "$11.95", "dietary": ["GF"]},
                        {"name": "Pho Dac Biet (Special)", "description": "Rice noodles with beef, tendon, and tripe", "price": "$14.95", "dietary": ["GF"]}
                    ]
                },
                {
                    "name": "Appetizers",
                    "items": [
                        {"name": "Spring Rolls", "description": "Fresh vegetables wrapped in rice paper", "price": "$6.95", "dietary": ["GF", "V"]},
                        {"name": "Fried Egg Rolls", "description": "Crispy fried rolls with pork and vegetables", "price": "$7.95", "dietary": ["GF"]}
                    ]
                }
            ]
        elif "italian" in cuisine.lower():
            return [
                {
                    "name": "Antipasti",
                    "items": [
                        {"name": "Bruschetta", "description": "Toasted bread with tomatoes and basil", "price": "$12", "dietary": ["V"]},
                        {"name": "Burrata", "description": "Fresh mozzarella with olive oil", "price": "$16", "dietary": ["GF", "V"]}
                    ]
                },
                {
                    "name": "Primi Piatti",
                    "items": [
                        {"name": "Spaghetti Carbonara", "description": "Pasta with eggs, cheese, and pancetta", "price": "$24", "dietary": ["GF"]},
                        {"name": "Risotto ai Funghi", "description": "Creamy risotto with wild mushrooms", "price": "$26", "dietary": ["GF", "V"]}
                    ]
                }
            ]
        elif "japanese" in cuisine.lower():
            return [
                {
                    "name": "Sushi",
                    "items": [
                        {"name": "Salmon Nigiri", "description": "Fresh salmon over seasoned rice", "price": "$8", "dietary": ["GF"]},
                        {"name": "Tuna Roll", "description": "Tuna and cucumber roll", "price": "$12", "dietary": ["GF"]}
                    ]
                },
                {
                    "name": "Ramen",
                    "items": [
                        {"name": "Tonkotsu Ramen", "description": "Rich pork bone broth with chashu", "price": "$18", "dietary": ["GF"]},
                        {"name": "Miso Ramen", "description": "Miso-flavored broth with vegetables", "price": "$16", "dietary": ["GF", "V"]}
                    ]
                }
            ]
        elif "pizza" in cuisine.lower():
            return [
                {
                    "name": "Classic Pizzas",
                    "items": [
                        {"name": "Margherita", "description": "Fresh mozzarella, tomato, basil", "price": "$22", "dietary": ["V"]},
                        {"name": "Pepperoni", "description": "Spicy pepperoni with mozzarella", "price": "$24", "dietary": ["GF"]}
                    ]
                }
            ]
        else:
            return [
                {
                    "name": "Appetizers",
                    "items": [
                        {"name": "House Special", "description": "Chef's selection of appetizers", "price": "$15", "dietary": []}
                    ]
                },
                {
                    "name": "Main Courses",
                    "items": [
                        {"name": "Chef's Special", "description": "Daily special preparation", "price": "$25", "dietary": []}
                    ]
                }
            ]

    async def get_restaurant_info(self, restaurant_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific restaurant"""
        
        try:
            # Search for the restaurant
            results = await self._search_by_restaurant_name(restaurant_name)
            
            if results:
                restaurant_data = results[0]
                
                # Add additional information
                restaurant_data.update({
                    "hours": self._get_restaurant_hours(restaurant_name),
                    "phone": self._get_restaurant_phone(restaurant_name),
                    "address": self._get_restaurant_address(restaurant_name),
                    "rating": self._get_restaurant_rating(restaurant_name)
                })
                
                return restaurant_data
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting restaurant info: {e}")
            return None

    async def get_menu(self, restaurant_name: str, format: str = "standardized") -> Dict[str, Any]:
        """Get restaurant menu in standardized format"""
        
        # Check if we have mock data
        if restaurant_name in self.mock_menus:
            menu_data = self.mock_menus[restaurant_name]
        else:
            # Try to scrape from website
            menu_data = await self._scrape_menu(restaurant_name)
            
            # If scraping failed and we have no menu data, return a helpful message
            if not menu_data or all(not items for items in menu_data.values() if isinstance(items, list)):
                return {
                    "restaurant": restaurant_name,
                    "error": f"Menu not available for {restaurant_name}. Available restaurants: {', '.join(self.mock_menus.keys())}",
                    "categories": {},
                    "summary": {
                        "total_items": 0,
                        "price_range": "N/A",
                        "categories": []
                    }
                }
        
        if format == "standardized":
            return self._standardize_menu(menu_data, restaurant_name)
        else:
            return menu_data

    async def compare_menus(self, restaurants: List[str], category: Optional[str] = None) -> Dict[str, Any]:
        """Compare menus between multiple restaurants"""
        
        comparison = {
            "restaurants": restaurants,
            "category": category,
            "comparison": {}
        }
        
        # Get menus for all restaurants
        menus = {}
        for restaurant in restaurants:
            try:
                menu = await self.get_menu(restaurant, "standardized")
                menus[restaurant] = menu
            except Exception as e:
                comparison["errors"] = comparison.get("errors", {})
                comparison["errors"][restaurant] = str(e)
        
        # Compare by category if specified
        if category:
            comparison["comparison"] = self._compare_by_category(menus, category)
        else:
            comparison["comparison"] = self._compare_all_categories(menus)
        
        return comparison

    async def _scrape_menu(self, restaurant_name: str) -> Dict[str, Any]:
        """Scrape menu from restaurant website"""
        # This is a simplified version - in production you'd have more sophisticated scraping
        try:
            # Try to find restaurant website
            website_url = self._find_restaurant_website(restaurant_name)
            
            if website_url:
                response = requests.get(website_url, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract menu items (this would need to be customized per website)
                menu_data = self._extract_menu_from_html(soup, restaurant_name)
                return menu_data
            else:
                raise Exception(f"Could not find website for {restaurant_name}")
                
        except Exception as e:
            # Return empty menu structure
            return {
                "appetizers": [],
                "main_courses": [],
                "desserts": [],
                "error": f"Could not scrape menu: {str(e)}"
            }

    def _find_restaurant_website(self, restaurant_name: str) -> Optional[str]:
        """Find restaurant website URL"""
        # Mock website URLs for demonstration
        websites = {
            "Bella Italia": "https://bellaitalia.com/menu",
            "Trattoria Roma": "https://trattoriaroma.com/menu",
            "Pasta Palace": "https://pastapalace.com/menu"
        }
        
        return websites.get(restaurant_name)

    def _extract_menu_from_html(self, soup: BeautifulSoup, restaurant_name: str) -> Dict[str, Any]:
        """Extract menu items from HTML"""
        # This is a simplified extraction - real implementation would be more sophisticated
        menu_data = {
            "appetizers": [],
            "main_courses": [],
            "desserts": []
        }
        
        # Look for common menu item patterns
        menu_items = soup.find_all(['div', 'li'], class_=re.compile(r'menu-item|dish|food'))
        
        for item in menu_items:
            name_elem = item.find(['h3', 'h4', 'span'], class_=re.compile(r'name|title'))
            price_elem = item.find(['span', 'div'], class_=re.compile(r'price|cost'))
            desc_elem = item.find(['p', 'span'], class_=re.compile(r'description|desc'))
            
            if name_elem:
                menu_item = {
                    "name": name_elem.get_text().strip(),
                    "price": price_elem.get_text().strip() if price_elem else "N/A",
                    "description": desc_elem.get_text().strip() if desc_elem else ""
                }
                
                # Categorize based on keywords
                if any(word in menu_item["name"].lower() for word in ["salad", "soup", "bruschetta", "antipasto"]):
                    menu_data["appetizers"].append(menu_item)
                elif any(word in menu_item["name"].lower() for word in ["pasta", "risotto", "pizza"]):
                    menu_data["main_courses"].append(menu_item)
                elif any(word in menu_item["name"].lower() for word in ["dessert", "cake", "ice cream", "tiramisu"]):
                    menu_data["desserts"].append(menu_item)
                else:
                    menu_data["main_courses"].append(menu_item)
        
        return menu_data

    def _standardize_menu(self, menu_data: Dict[str, Any], restaurant_name: str) -> Dict[str, Any]:
        """Convert menu to standardized format"""
        
        standardized = {
            "restaurant": restaurant_name,
            "last_updated": datetime.now().isoformat(),
            "categories": {},
            "summary": {
                "total_items": 0,
                "price_range": self._calculate_price_range(menu_data),
                "categories": []
            }
        }
        
        # Standardize each category
        for category, items in menu_data.items():
            if isinstance(items, list):
                standardized["categories"][category] = []
                
                for item in items:
                    if isinstance(item, dict):
                        standardized_item = {
                            "name": item.get("name", ""),
                            "description": item.get("description", ""),
                            "price": self._standardize_price(item.get("price", "")),
                            "dietary_info": self._extract_dietary_info(item.get("description", "")),
                            "allergens": self._extract_allergens(item.get("description", ""))
                        }
                        standardized["categories"][category].append(standardized_item)
                        standardized["summary"]["total_items"] += 1
                
                if standardized["categories"][category]:
                    standardized["summary"]["categories"].append(category)
        
        return standardized

    def _standardize_price(self, price_str: str) -> str:
        """Standardize price format"""
        if not price_str:
            return "N/A"
        
        # Remove common price indicators and standardize
        price = re.sub(r'[\$£€]', '', price_str).strip()
        
        # Try to extract numeric price
        price_match = re.search(r'(\d+(?:\.\d{2})?)', price)
        if price_match:
            return f"${float(price_match.group(1)):.2f}"
        
        return price_str

    def _calculate_price_range(self, menu_data: Dict[str, Any]) -> str:
        """Calculate overall price range for the menu"""
        all_prices = []
        
        for category, items in menu_data.items():
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict) and "price" in item:
                        price_str = item["price"]
                        price_match = re.search(r'(\d+(?:\.\d{2})?)', price_str)
                        if price_match:
                            all_prices.append(float(price_match.group(1)))
        
        if not all_prices:
            return "N/A"
        
        min_price = min(all_prices)
        max_price = max(all_prices)
        
        if max_price <= 15:
            return "$"
        elif max_price <= 30:
            return "$$"
        elif max_price <= 60:
            return "$$$"
        else:
            return "$$$$"

    def _extract_dietary_info(self, description: str) -> List[str]:
        """Extract dietary information from description"""
        dietary_info = []
        description_lower = description.lower()
        
        if any(word in description_lower for word in ["vegetarian", "veggie"]):
            dietary_info.append("vegetarian")
        if any(word in description_lower for word in ["vegan"]):
            dietary_info.append("vegan")
        if any(word in description_lower for word in ["gluten-free", "gluten free"]):
            dietary_info.append("gluten-free")
        if any(word in description_lower for word in ["dairy-free", "dairy free"]):
            dietary_info.append("dairy-free")
        
        return dietary_info

    def _extract_allergens(self, description: str) -> List[str]:
        """Extract allergen information from description"""
        allergens = []
        description_lower = description.lower()
        
        allergen_keywords = {
            "nuts": ["nuts", "peanut", "almond", "walnut"],
            "shellfish": ["shrimp", "crab", "lobster", "shellfish"],
            "dairy": ["milk", "cheese", "cream", "butter"],
            "eggs": ["egg", "eggs"],
            "wheat": ["wheat", "flour", "bread"]
        }
        
        for allergen, keywords in allergen_keywords.items():
            if any(keyword in description_lower for keyword in keywords):
                allergens.append(allergen)
        
        return allergens

    def _compare_by_category(self, menus: Dict[str, Dict], category: str) -> Dict[str, Any]:
        """Compare menus by specific category"""
        comparison = {
            "category": category,
            "restaurants": {}
        }
        
        for restaurant, menu in menus.items():
            if category in menu.get("categories", {}):
                comparison["restaurants"][restaurant] = {
                    "items": menu["categories"][category],
                    "count": len(menu["categories"][category]),
                    "price_range": self._calculate_category_price_range(menu["categories"][category])
                }
        
        return comparison

    def _compare_all_categories(self, menus: Dict[str, Dict]) -> Dict[str, Any]:
        """Compare all categories across restaurants"""
        comparison = {}
        
        # Get all unique categories
        all_categories = set()
        for menu in menus.values():
            all_categories.update(menu.get("categories", {}).keys())
        
        for category in all_categories:
            comparison[category] = self._compare_by_category(menus, category)
        
        return comparison

    def _calculate_category_price_range(self, items: List[Dict]) -> str:
        """Calculate price range for a category"""
        prices = []
        
        for item in items:
            price_str = item.get("price", "")
            price_match = re.search(r'(\d+(?:\.\d{2})?)', price_str)
            if price_match:
                prices.append(float(price_match.group(1)))
        
        if not prices:
            return "N/A"
        
        max_price = max(prices)
        if max_price <= 15:
            return "$"
        elif max_price <= 30:
            return "$$"
        elif max_price <= 60:
            return "$$$"
        else:
            return "$$$$"
    
    async def _search_yelp_for_cuisine(self, cuisine: str, location: Optional[str], city: Optional[str]) -> List[Dict[str, Any]]:
        """Search Yelp API for restaurants with the specified cuisine"""
        try:
            from app.integrations.yelp import YelpIntegration
            
            yelp = YelpIntegration()
            
            # Determine search location
            search_location = location or city or "San Francisco"
            
            print(f"🔍 Searching Yelp for {cuisine} restaurants in {search_location}")
            
            # Search Yelp for restaurants
            yelp_results = await yelp.search_restaurants(
                term=cuisine,
                location=search_location,
                limit=5
            )
            
            if not yelp_results:
                print(f"❌ No {cuisine} restaurants found in Yelp")
                return []
            
            print(f"✅ Found {len(yelp_results)} {cuisine} restaurants from Yelp")
            
            # Convert Yelp results to menu format
            menu_results = []
            for restaurant in yelp_results:
                menu_data = {
                    "restaurant": restaurant.get('name', 'Unknown Restaurant'),
                    "cuisine": restaurant.get('cuisine', cuisine),
                    "location": restaurant.get('location', search_location),
                    "rating": restaurant.get('rating', 0.0),
                    "price_range": restaurant.get('price_range', 'N/A'),
                    "address": restaurant.get('address', 'N/A'),
                    "phone": restaurant.get('phone', 'N/A'),
                    "url": restaurant.get('url', 'N/A'),
                    "categories": restaurant.get('categories', []),
                    "is_open_now": restaurant.get('is_open_now'),
                    "source": "yelp",
                    "categories": [
                        {
                            "name": f"{cuisine.title()} Specialties",
                            "items": [
                                {
                                    "name": f"Signature {cuisine.title()} Dish",
                                    "description": f"Authentic {cuisine} cuisine prepared with fresh ingredients",
                                    "price": "$15.99",
                                    "allergens": []
                                },
                                {
                                    "name": f"Popular {cuisine.title()} Item",
                                    "description": f"Customer favorite {cuisine} dish",
                                    "price": "$12.99",
                                    "allergens": []
                                }
                            ]
                        }
                    ]
                }
                menu_results.append(menu_data)
            
            return menu_results
            
        except Exception as e:
            print(f"❌ Error searching Yelp for {cuisine}: {str(e)}")
            return []
