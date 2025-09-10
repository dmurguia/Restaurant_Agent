import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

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

interface RestaurantCardProps {
  restaurant: Restaurant;
}

export const RestaurantCard = ({ restaurant }: RestaurantCardProps) => {
  // Helper functions to get the correct field values
  const getRestaurantName = () => restaurant.restaurant_name || restaurant.name || 'Unknown Restaurant';
  const getImageUrl = () => restaurant.image_url || restaurant.imageUrl;
  const getPriceRange = () => restaurant.price_range || restaurant.priceRange || 'N/A';
  const getRestaurantId = () => restaurant.restaurant_id || restaurant.id || 'unknown';

  return (
    <Card className="overflow-hidden transition-all duration-300 hover:shadow-soft">
      <div className="flex flex-col sm:flex-row">
        <div className="h-48 sm:h-auto sm:w-48 bg-muted flex items-center justify-center overflow-hidden">
          {getImageUrl() ? (
            <img 
              src={getImageUrl()} 
              alt={getRestaurantName()}
              className="h-full w-full object-cover"
              onError={(e) => {
                // Fallback to placeholder if image fails to load
                e.currentTarget.style.display = 'none';
                e.currentTarget.nextElementSibling?.classList.remove('hidden');
              }}
            />
          ) : null}
          <div className={`text-muted-foreground text-sm ${getImageUrl() ? 'hidden' : ''}`}>
            Restaurant Image
          </div>
        </div>
        
        <div className="flex-1 p-4">
          <div className="mb-2 flex items-start justify-between">
            <div>
              <h3 className="font-semibold text-foreground text-xl mb-1">{getRestaurantName()}</h3>
              <p className="text-muted-foreground text-base">{restaurant.cuisine} • {restaurant.location}</p>
            </div>
            <div className="flex items-center gap-1">
              <svg className="h-4 w-4 text-accent fill-current" viewBox="0 0 20 20">
                <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.196-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z"/>
              </svg>
              <span className="text-base font-medium text-foreground">{restaurant.rating}</span>
              <span className="text-muted-foreground text-base ml-1">{getPriceRange()}</span>
            </div>
          </div>

          {restaurant.description && (
            <p className="text-muted-foreground text-base mb-3">{restaurant.description}</p>
          )}

          {/* Reviews */}
          {restaurant.reviews && restaurant.reviews.length > 0 && (
            <div className="mb-3">
              <div className="text-sm text-muted-foreground mb-1">Featured Reviews:</div>
              {restaurant.reviews.slice(0, 2).map((review, index) => (
                <div key={index} className="text-sm text-muted-foreground mb-1">
                  <span className="font-medium text-foreground">{review.source}:</span> "{review.excerpt}"
                </div>
              ))}
            </div>
          )}

          {/* Availability */}
          <div className="mb-4">
            <div className="text-base font-medium text-foreground mb-2">Available Times:</div>
            <div className="flex flex-wrap gap-2">
              {/* Handle new data structure (single time per restaurant) */}
              {restaurant.date && restaurant.time ? (
                <div className="text-sm">
                  <div className="font-medium text-foreground">{restaurant.date}</div>
                  <div className="flex gap-1 mt-1">
                    {restaurant.time === "None available" || restaurant.time === "Check availability" ? (
                      <Badge variant="outline" className="text-sm text-muted-foreground">
                        {restaurant.time}
                      </Badge>
                    ) : (
                      <Badge variant="secondary" className="text-sm">
                        {restaurant.time}
                      </Badge>
                    )}
                  </div>
                  <div className="text-muted-foreground text-sm mt-1">
                    Party size: {restaurant.party_size || 2} • via Yelp
                  </div>
                </div>
              ) : restaurant.availability && restaurant.availability.length > 0 ? (
                /* Handle old data structure (array of availability) */
                restaurant.availability.map((slot, index) => (
                  <div key={index} className="text-sm">
                    <div className="font-medium text-foreground">{slot.date}</div>
                    <div className="flex gap-1 mt-1">
                      {slot.times.map((time, timeIndex) => (
                        <Badge 
                          key={timeIndex} 
                          variant={time === "None available" || time === "Check availability" ? "outline" : "secondary"} 
                          className={`text-sm ${time === "None available" || time === "Check availability" ? "text-muted-foreground" : ""}`}
                        >
                          {time}
                        </Badge>
                      ))}
                    </div>
                    <div className="text-muted-foreground text-sm mt-1">via {slot.platform}</div>
                  </div>
                ))
              ) : (
                <div className="text-sm text-muted-foreground">No availability information</div>
              )}
            </div>
          </div>

          {/* Actions */}
          <div className="flex gap-2">
            {restaurant.reservation_url && (
              <Button 
                size="sm" 
                variant="default"
                onClick={() => window.open(restaurant.reservation_url, '_blank')}
              >
                Book Now
              </Button>
            )}
            {restaurant.url && (
              <Button 
                size="sm" 
                variant="outline"
                onClick={() => window.open(restaurant.url, '_blank')}
              >
                View on Yelp
              </Button>
            )}
            {restaurant.phone && (
              <Button 
                size="sm" 
                variant="outline"
                onClick={() => window.open(`tel:${restaurant.phone}`, '_self')}
              >
                Call Restaurant
              </Button>
            )}
          </div>
        </div>
      </div>
    </Card>
  );
};