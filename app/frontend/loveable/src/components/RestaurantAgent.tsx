import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card } from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";
import { RestaurantCard } from "@/components/RestaurantCard";
import { MenuDisplay } from "@/components/MenuDisplay";
import { RestaurantMap } from "@/components/RestaurantMap";
import aiIcon from "@/assets/ai-agent-icon.jpg";

interface Message {
  id: string;
  type: 'user' | 'agent';
  content: string;
  restaurants?: Restaurant[];
  menu?: MenuData;
  timestamp: Date;
  data?: any;
  suggestions?: string[];
}

interface Restaurant {
  id?: string;
  restaurant_id?: string;
  restaurant_name?: string;
  name?: string;
  cuisine: string;
  location: string;
  rating: number;
  price_range?: string;
  priceRange?: string;
  image_url?: string;
  imageUrl?: string;
  description?: string;
  available?: boolean;
  date?: string;
  time?: string;
  party_size?: number;
  reservation_url?: string;
  url?: string;
  phone?: string;
  coordinates?: {
    latitude: number;
    longitude: number;
  };
  availability?: {
    date: string;
    times: string[];
    platform: string;
  }[];
  reviews?: {
    source: string;
    excerpt: string;
    rating: number;
  }[];
}

interface MenuData {
  restaurant: string;
  categories: {
    name: string;
    items: {
      name: string;
      description: string;
      price: string;
      dietary?: string[];
    }[];
  }[];
}

// API configuration
const API_BASE_URL = "http://localhost:8000";

const callApi = async (endpoint: string, method: string = "GET", data: any = null) => {
  try {
    const url = `${API_BASE_URL}${endpoint}`;
    const options: RequestInit = {
      method,
      headers: {
        'Content-Type': 'application/json',
      },
    };

    if (data && method !== "GET") {
      options.body = JSON.stringify(data);
    }

    const response = await fetch(url, options);
    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    console.error('API call failed:', error);
    throw error;
  }
};

const chatWithAgent = async (message: string) => {
  try {
    const data = {
      message: message,
      user_id: "demo_user",
      context: {}
    };
    
    const response = await callApi("/chat", "POST", data);
    return response;
  } catch (error) {
    console.error('Error communicating with agent:', error);
    return {
      response: "I encountered an error. Please try again.",
      suggestions: [],
      data: null
    };
  }
};

export const RestaurantAgent = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      type: "agent",
      content: "Hello! I'm your restaurant AI assistant. I can help you find reservations, explore menus, and make bookings across all major platforms. What kind of dining experience are you looking for?",
      timestamp: new Date()
    }
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [showMapView, setShowMapView] = useState(false);
  const [restaurantPage, setRestaurantPage] = useState<{[messageId: string]: number}>({});

  // Pagination helper functions
  const getCurrentPage = (messageId: string) => restaurantPage[messageId] || 0;
  const setCurrentPage = (messageId: string, page: number) => {
    setRestaurantPage(prev => ({ ...prev, [messageId]: page }));
  };
  
  const getPaginatedRestaurants = (restaurants: Restaurant[], messageId: string) => {
    const currentPage = getCurrentPage(messageId);
    const itemsPerPage = 5;
    const startIndex = currentPage * itemsPerPage;
    const endIndex = startIndex + itemsPerPage;
    return restaurants.slice(startIndex, endIndex);
  };
  
  const getTotalPages = (restaurants: Restaurant[]) => {
    return Math.ceil(restaurants.length / 5);
  };

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: "user", 
      content: input,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    try {
      // Call the real backend API
      const response = await chatWithAgent(input);
      
      const agentResponse: Message = {
        id: (Date.now() + 1).toString(),
        type: "agent",
        content: response.response || "I'm sorry, I couldn't process your request.",
        data: response.data,
        suggestions: response.suggestions,
        timestamp: new Date()
      };

      // Process the response data to extract restaurants and menus
      if (response.data) {
        if (response.data.reservations) {
          // Convert backend reservation format to frontend format
          const restaurants = response.data.reservations.map((res: any) => ({
            id: res.restaurant_id || res.id || Math.random().toString(),
            restaurant_name: res.restaurant_name,
            name: res.restaurant_name, // For backward compatibility
            cuisine: res.cuisine || "Unknown",
            location: res.location || "Unknown",
            rating: res.rating || 4.5,
            price_range: res.price_range,
            priceRange: res.price_range, // For backward compatibility
            image_url: res.image_url,
            imageUrl: res.image_url, // For backward compatibility
            description: `Restaurant in ${res.location}`,
            available: res.available,
            date: res.date,
            time: res.time,
            party_size: res.party_size,
            reservation_url: res.reservation_url,
            url: res.url,
            phone: res.phone,
            coordinates: res.coordinates,
            availability: [{
              date: res.date,
              times: [res.time],
              platform: res.platform || "Unknown"
            }],
            reviews: []
          }));
          agentResponse.restaurants = restaurants;
        }
        
        if (response.data.menu) {
          // Convert backend menu format to frontend format
          agentResponse.menu = {
            restaurant: response.data.menu.restaurant || "Unknown Restaurant",
            categories: response.data.menu.categories || []
          };
        }
      }

      setMessages(prev => [...prev, agentResponse]);
    } catch (error) {
      console.error('Error getting agent response:', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: "agent",
        content: "I'm sorry, I encountered an error. Please try again.",
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSuggestionClick = async (suggestion: string) => {
    setInput(suggestion);
    // Auto-send the suggestion
    setTimeout(() => {
      handleSend();
    }, 100);
  };

  const handleRestaurantSelect = (restaurant: Restaurant) => {
    const restaurantName = restaurant.restaurant_name || restaurant.name || 'Unknown Restaurant';
    const agentResponse: Message = {
      id: Date.now().toString(),
      type: "agent",
      content: `You selected ${restaurantName}. Here are the details:`,
      restaurants: [restaurant],
      timestamp: new Date()
    };
    setMessages(prev => [...prev, agentResponse]);
  };

  const currentRestaurants = messages
    .filter(msg => msg.restaurants)
    .flatMap(msg => msg.restaurants!)
    .filter((restaurant, index, self) => 
      index === self.findIndex(r => r.id === restaurant.id)
    );

  return (
    <Card className="mx-auto max-w-4xl shadow-elegant">
      <div className="flex h-[700px] flex-col">
        {/* Header */}
        <div className="border-b border-border p-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="h-10 w-10 overflow-hidden rounded-lg">
                <img src={aiIcon} alt="AI Assistant" className="h-full w-full object-cover" />
              </div>
              <div>
                <h2 className="text-lg font-semibold text-foreground">Restaurant AI Assistant</h2>
                <p className="text-base text-muted-foreground">Unified reservations & dining intelligence</p>
              </div>
            </div>
            {currentRestaurants.length > 0 && (
              <div className="flex gap-2">
                <Button
                  variant={showMapView ? "secondary" : "outline"}
                  size="sm"
                  onClick={() => setShowMapView(false)}
                >
                  Chat
                </Button>
                <Button
                  variant={showMapView ? "outline" : "secondary"}
                  size="sm"
                  onClick={() => setShowMapView(true)}
                >
                  Map View
                </Button>
              </div>
            )}
          </div>
        </div>

        {/* Content */}
        {showMapView && currentRestaurants.length > 0 ? (
          <div className="flex-1 p-4">
            <RestaurantMap 
              restaurants={currentRestaurants}
              onRestaurantSelect={handleRestaurantSelect}
            />
          </div>
        ) : (
          <ScrollArea className="flex-1 p-4">
            <div className="space-y-4">
              {messages.map((message) => (
                <div key={message.id} className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[80%] ${message.type === 'user' ? 'bg-primary text-primary-foreground' : 'bg-muted text-muted-foreground'} rounded-lg p-4`}>
                    <p className="text-base">{message.content}</p>
                    
                    {message.restaurants && (
                      <div className="mt-4">
                        <div className="grid gap-3">
                          {getPaginatedRestaurants(message.restaurants, message.id).map((restaurant) => (
                            <RestaurantCard key={restaurant.id} restaurant={restaurant} />
                          ))}
                        </div>
                        
                        {getTotalPages(message.restaurants) > 1 && (
                          <div className="mt-4 flex items-center justify-between">
                            <div className="text-sm text-muted-foreground">
                              Showing {getCurrentPage(message.id) * 5 + 1}-{Math.min((getCurrentPage(message.id) + 1) * 5, message.restaurants.length)} of {message.restaurants.length} restaurants
                            </div>
                            <div className="flex gap-2">
                              <Button
                                variant="outline"
                                size="sm"
                                onClick={() => setCurrentPage(message.id, getCurrentPage(message.id) - 1)}
                                disabled={getCurrentPage(message.id) === 0}
                              >
                                Previous
                              </Button>
                              <Button
                                variant="outline"
                                size="sm"
                                onClick={() => setCurrentPage(message.id, getCurrentPage(message.id) + 1)}
                                disabled={getCurrentPage(message.id) >= getTotalPages(message.restaurants) - 1}
                              >
                                Next
                              </Button>
                            </div>
                          </div>
                        )}
                      </div>
                    )}

                    {message.menu && (
                      <div className="mt-4">
                        <MenuDisplay menu={message.menu} />
                      </div>
                    )}

                    {message.suggestions && message.suggestions.length > 0 && (
                      <div className="mt-4">
                        <p className="text-base text-muted-foreground mb-2">Quick Actions:</p>
                        <div className="flex flex-wrap gap-2">
                          {message.suggestions.map((suggestion, index) => (
                            <button
                              key={index}
                              onClick={() => handleSuggestionClick(suggestion)}
                              className="rounded-full bg-muted hover:bg-accent px-4 py-2 text-base text-muted-foreground hover:text-accent-foreground transition-colors cursor-pointer border border-border hover:border-accent"
                            >
                              {suggestion}
                            </button>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))}
              
              {isLoading && (
                <div className="flex justify-start">
                  <div className="bg-muted rounded-lg p-3">
                    <div className="flex items-center gap-2">
                      <div className="h-2 w-2 rounded-full bg-primary animate-pulse" />
                      <div className="h-2 w-2 rounded-full bg-primary animate-pulse delay-100" />
                      <div className="h-2 w-2 rounded-full bg-primary animate-pulse delay-200" />
                      <span className="text-base text-muted-foreground ml-2">Searching restaurants...</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </ScrollArea>
        )}

        {/* Input */}
        <div className="border-t border-border p-6 bg-gradient-to-r from-muted/20 via-muted/30 to-muted/20 shadow-lg">
          {/* Suggestion Prompts */}
          {messages.length <= 1 && (
            <div className="mb-6">
              <div className="flex items-center gap-2 mb-4">
                <div className="h-2 w-2 rounded-full bg-primary animate-pulse"></div>
                <p className="text-lg font-semibold text-foreground">Start your conversation here</p>
              </div>
              <p className="text-base text-muted-foreground mb-3">Try asking me about:</p>
              <div className="flex flex-wrap gap-2">
                {[
                  "Find reservations in NYC for tonight",
                  "Show me Italian restaurants with availability",
                  "What's on the menu at Le Bernardin?",
                  "Book a table for 4 at 7pm tomorrow",
                  "Call Osteria Francescana for availability",
                  "Best restaurants in SoHo with Michelin stars"
                ].map((prompt, index) => (
                  <button
                    key={index}
                    onClick={() => handleSuggestionClick(prompt)}
                    className="rounded-full bg-muted hover:bg-accent px-4 py-2 text-base text-muted-foreground hover:text-accent-foreground transition-colors cursor-pointer border border-border hover:border-accent"
                  >
                    {prompt}
                  </button>
                ))}
              </div>
            </div>
          )}
          
          <div className="flex gap-3">
            <Input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about reservations, menus, or restaurant recommendations..."
              onKeyPress={(e) => e.key === 'Enter' && handleSend()}
              className="flex-1 h-12 text-lg px-4 border-2 border-primary/20 focus:border-primary transition-colors"
            />
            <Button 
              onClick={handleSend} 
              disabled={isLoading} 
              variant="default"
              size="lg"
              className="h-12 px-8 text-lg font-semibold"
            >
              Send
            </Button>
          </div>
        </div>
      </div>
    </Card>
  );
};