import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

interface Restaurant {
  id: string;
  name: string;
  cuisine: string;
  location: string;
  rating: number;
  priceRange: string;
  availability: {
    date: string;
    times: string[];
    platform: string;
  }[];
  imageUrl: string;
  description: string;
  reviews: {
    source: string;
    excerpt: string;
    rating: number;
  }[];
}

interface RestaurantCardProps {
  restaurant: Restaurant;
}

export const RestaurantCard = ({ restaurant }: RestaurantCardProps) => {
  return (
    <Card className="overflow-hidden transition-all duration-300 hover:shadow-soft">
      <div className="flex flex-col sm:flex-row">
        <div className="h-48 sm:h-auto sm:w-48 bg-muted flex items-center justify-center">
          <div className="text-muted-foreground text-sm">Restaurant Image</div>
        </div>
        
        <div className="flex-1 p-4">
          <div className="mb-2 flex items-start justify-between">
            <div>
              <h3 className="font-semibold text-foreground text-lg">{restaurant.name}</h3>
              <p className="text-muted-foreground text-sm">{restaurant.cuisine} • {restaurant.location}</p>
            </div>
            <div className="flex items-center gap-1">
              <svg className="h-4 w-4 text-accent fill-current" viewBox="0 0 20 20">
                <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.196-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z"/>
              </svg>
              <span className="text-sm font-medium text-foreground">{restaurant.rating}</span>
              <span className="text-muted-foreground text-sm ml-1">{restaurant.priceRange}</span>
            </div>
          </div>

          <p className="text-muted-foreground text-sm mb-3">{restaurant.description}</p>

          {/* Reviews */}
          {restaurant.reviews.length > 0 && (
            <div className="mb-3">
              <div className="text-xs text-muted-foreground mb-1">Featured Reviews:</div>
              {restaurant.reviews.slice(0, 2).map((review, index) => (
                <div key={index} className="text-xs text-muted-foreground mb-1">
                  <span className="font-medium text-foreground">{review.source}:</span> "{review.excerpt}"
                </div>
              ))}
            </div>
          )}

          {/* Availability */}
          <div className="mb-4">
            <div className="text-sm font-medium text-foreground mb-2">Available Times:</div>
            <div className="flex flex-wrap gap-2">
              {restaurant.availability.map((slot, index) => (
                <div key={index} className="text-xs">
                  <div className="font-medium text-foreground">{slot.date}</div>
                  <div className="flex gap-1 mt-1">
                    {slot.times.map((time, timeIndex) => (
                      <Badge key={timeIndex} variant="secondary" className="text-xs">
                        {time}
                      </Badge>
                    ))}
                  </div>
                  <div className="text-muted-foreground text-xs mt-1">via {slot.platform}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Actions */}
          <div className="flex gap-2">
            <Button size="sm" variant="default">
              Book Now
            </Button>
            <Button size="sm" variant="outline">
              View Menu
            </Button>
            <Button size="sm" variant="outline">
              Call Restaurant
            </Button>
          </div>
        </div>
      </div>
    </Card>
  );
};