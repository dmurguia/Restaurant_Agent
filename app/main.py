from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn
import os
from dotenv import load_dotenv

from app.services.agent_service import RestaurantAgent
from app.services.reservation_service import ReservationService
from app.services.menu_service import MenuService
from app.services.enrichment_service import EnrichmentService
from app.services.call_service import CallService
# from app.models.database import get_db

load_dotenv()

app = FastAPI(
    title="Restaurant Agent AI",
    description="AI-powered restaurant management system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
agent = RestaurantAgent()
reservation_service = ReservationService()
menu_service = MenuService()
enrichment_service = EnrichmentService()
call_service = CallService()

# Pydantic models
class ChatRequest(BaseModel):
    message: str
    user_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    response: str
    suggestions: List[str]
    data: Optional[Dict[str, Any]] = None

class ReservationRequest(BaseModel):
    restaurant_name: str
    date: str
    time: str
    party_size: int
    platform: Optional[str] = None

class MenuRequest(BaseModel):
    restaurant_name: str
    format: Optional[str] = "standardized"

class EnrichmentRequest(BaseModel):
    restaurant_name: str
    sources: List[str] = ["eater", "yelp", "google"]

class CallRequest(BaseModel):
    restaurant_name: str
    phone_number: str
    date: str
    time: str
    party_size: int
    special_requests: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "Restaurant Agent AI is running!"}

@app.post("/chat", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest):
    """Main chat endpoint for interacting with the restaurant agent"""
    try:
        response = await agent.process_message(request.message, request.user_id, request.context)
        return ChatResponse(**response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/reservations/search")
async def search_reservations(
    restaurant_name: Optional[str] = None,
    date: Optional[str] = None,
    time: Optional[str] = None,
    party_size: Optional[int] = None,
    cuisine: Optional[str] = None,
    location: Optional[str] = None
):
    """Search for available reservations across all platforms"""
    try:
        results = await reservation_service.search_availability(
            restaurant_name=restaurant_name,
            date=date,
            time=time,
            party_size=party_size,
            cuisine=cuisine,
            location=location
        )
        return {"reservations": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reservations/book")
async def book_reservation(request: ReservationRequest):
    """Book a reservation on the specified platform"""
    try:
        result = await reservation_service.book_reservation(
            restaurant_name=request.restaurant_name,
            date=request.date,
            time=request.time,
            party_size=request.party_size,
            platform=request.platform
        )
        return {"booking": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/menus/{restaurant_name}")
async def get_menu(restaurant_name: str, format: str = "standardized"):
    """Get restaurant menu in standardized format"""
    try:
        menu = await menu_service.get_menu(restaurant_name, format)
        return {"menu": menu}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/menus/compare")
async def compare_menus(restaurants: List[str], category: Optional[str] = None):
    """Compare menus between multiple restaurants"""
    try:
        comparison = await menu_service.compare_menus(restaurants, category)
        return {"comparison": comparison}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/enrich")
async def enrich_restaurant_info(request: EnrichmentRequest):
    """Enrich restaurant information from multiple sources"""
    try:
        enriched_data = await enrichment_service.enrich_restaurant(
            request.restaurant_name,
            request.sources
        )
        return {"enriched_data": enriched_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/call")
async def make_restaurant_call(request: CallRequest):
    """Make an AI-assisted call to a restaurant"""
    try:
        call_result = await call_service.make_call(
            restaurant_name=request.restaurant_name,
            phone_number=request.phone_number,
            date=request.date,
            time=request.time,
            party_size=request.party_size,
            special_requests=request.special_requests
        )
        return {"call_result": call_result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/platforms")
async def get_available_platforms():
    """Get list of available booking platforms"""
    return {
        "platforms": [
            {"name": "OpenTable", "status": "available"},
            {"name": "Resy", "status": "available"},
            {"name": "Yelp", "status": "available"},
            {"name": "Google", "status": "available"}
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "services": {
        "agent": "running",
        "reservations": "running",
        "menus": "running",
        "enrichment": "running",
        "calls": "running"
    }}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
