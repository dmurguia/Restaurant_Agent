import asyncio
import json
import re
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import requests
from datetime import datetime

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
