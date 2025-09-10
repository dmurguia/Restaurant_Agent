#!/usr/bin/env python3
"""
Simple test for Yelp API integration
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_yelp():
    print("🧪 Testing Yelp API Integration")
    print("=" * 40)
    
    # Check API key
    api_key = os.getenv("YELP_API_KEY")
    if not api_key:
        print("❌ No Yelp API key found")
        return False
    
    print(f"✅ API key loaded: {api_key[:20]}...")
    
    try:
        # Import and test Yelp integration
        from app.integrations.yelp import YelpIntegration
        
        yelp = YelpIntegration()
        print("✅ YelpIntegration imported successfully")
        
        # Test basic search
        print("\n🔍 Testing restaurant search...")
        results = await yelp.search_restaurants(
            term="restaurants",
            location="San Francisco, CA",
            limit=3
        )
        
        if results:
            print(f"✅ Found {len(results)} restaurants!")
            for i, restaurant in enumerate(results[:2], 1):
                print(f"  {i}. {restaurant['name']} - {restaurant['rating']}⭐")
                print(f"     Address: {restaurant['address']}")
                print(f"     Price: {restaurant['price_range']}")
                print()
            
            # Test getting details for first restaurant
            print("🏪 Testing restaurant details...")
            first_id = results[0]['id']
            details = await yelp.get_restaurant_details(first_id)
            
            if details and 'name' in details:
                print(f"✅ Got details for: {details['name']}")
                print(f"   Phone: {details.get('phone', 'N/A')}")
                print(f"   Hours available: {'Yes' if details.get('hours') else 'No'}")
                print(f"   Photos available: {len(details.get('photos', []))}")
                print(f"   Reviews available: {len(details.get('reviews', []))}")
            else:
                print("❌ Could not get restaurant details")
                return False
                
        else:
            print("❌ No restaurants found")
            return False
            
        print("\n🎉 All tests passed! Yelp integration is working.")
        return True
        
    except Exception as e:
        print(f"❌ Error testing Yelp integration: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_yelp())
    if success:
        print("\n✅ Yelp integration is confirmed working!")
    else:
        print("\n❌ Yelp integration has issues.")
