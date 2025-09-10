import React, { useEffect, useRef, useState } from 'react';
import mapboxgl from 'mapbox-gl';
import 'mapbox-gl/dist/mapbox-gl.css';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { RestaurantCard } from '@/components/RestaurantCard';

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

interface RestaurantMapProps {
  restaurants: Restaurant[];
  onRestaurantSelect: (restaurant: Restaurant) => void;
}

export const RestaurantMap: React.FC<RestaurantMapProps> = ({ 
  restaurants, 
  onRestaurantSelect 
}) => {
  const mapContainer = useRef<HTMLDivElement>(null);
  const map = useRef<mapboxgl.Map | null>(null);
  const [mapboxToken, setMapboxToken] = useState('');
  const [selectedRestaurant, setSelectedRestaurant] = useState<Restaurant | null>(null);
  const markersRef = useRef<mapboxgl.Marker[]>([]);

  useEffect(() => {
    if (!mapContainer.current || !mapboxToken) return;

    // Initialize map
    mapboxgl.accessToken = mapboxToken;
    
    map.current = new mapboxgl.Map({
      container: mapContainer.current,
      style: 'mapbox://styles/mapbox/light-v11',
      center: [-74.006, 40.7128], // NYC center
      zoom: 12,
    });

    // Add navigation controls
    map.current.addControl(
      new mapboxgl.NavigationControl(),
      'top-right'
    );

    return () => {
      map.current?.remove();
    };
  }, [mapboxToken]);

  useEffect(() => {
    if (!map.current || !mapboxToken) return;

    // Clear existing markers
    markersRef.current.forEach(marker => marker.remove());
    markersRef.current = [];

    // Add restaurant markers
    restaurants.forEach((restaurant) => {
      // Handle new coordinate structure (latitude/longitude object) or old structure (lng/lat array)
      let coordinates: [number, number];
      if (restaurant.coordinates && typeof restaurant.coordinates === 'object' && 'latitude' in restaurant.coordinates) {
        // New structure: {latitude, longitude}
        coordinates = [restaurant.coordinates.longitude, restaurant.coordinates.latitude];
      } else if (Array.isArray(restaurant.coordinates)) {
        // Old structure: [lng, lat]
        coordinates = restaurant.coordinates;
      } else {
        // Fallback to random coordinates in San Francisco area
        coordinates = [
          -122.4194 + (Math.random() - 0.5) * 0.1, // Random SF area coordinates
          37.7749 + (Math.random() - 0.5) * 0.1
        ];
      }

      // Create marker element
      const el = document.createElement('div');
      el.className = 'restaurant-marker';
      el.innerHTML = `
        <div class="w-8 h-8 bg-primary rounded-full border-2 border-white shadow-lg flex items-center justify-center cursor-pointer hover:scale-110 transition-transform">
          <div class="w-3 h-3 bg-white rounded-full"></div>
        </div>
      `;

      // Create marker
      const marker = new mapboxgl.Marker(el)
        .setLngLat(coordinates)
        .addTo(map.current!);

      // Add click event
      el.addEventListener('click', () => {
        setSelectedRestaurant(restaurant);
        onRestaurantSelect(restaurant);
        
        // Center map on clicked marker
        map.current?.flyTo({
          center: coordinates,
          zoom: 14
        });
      });

      markersRef.current.push(marker);
    });

    // Fit map to show all markers
    if (restaurants.length > 0) {
      const bounds = new mapboxgl.LngLatBounds();
      restaurants.forEach(restaurant => {
        // Use the same coordinate handling logic
        let coordinates: [number, number];
        if (restaurant.coordinates && typeof restaurant.coordinates === 'object' && 'latitude' in restaurant.coordinates) {
          coordinates = [restaurant.coordinates.longitude, restaurant.coordinates.latitude];
        } else if (Array.isArray(restaurant.coordinates)) {
          coordinates = restaurant.coordinates;
        } else {
          coordinates = [
            -122.4194 + (Math.random() - 0.5) * 0.1,
            37.7749 + (Math.random() - 0.5) * 0.1
          ];
        }
        bounds.extend(coordinates);
      });
      
      map.current.fitBounds(bounds, {
        padding: 50,
        maxZoom: 15
      });
    }
  }, [restaurants, mapboxToken, onRestaurantSelect]);

  if (!mapboxToken) {
    return (
      <div className="flex flex-col items-center justify-center h-[400px] bg-muted rounded-lg p-6">
        <h3 className="text-lg font-semibold mb-4">Map View</h3>
        <p className="text-muted-foreground mb-4 text-center">
          Enter your Mapbox public token to view restaurants on the map.
          <br />
          Get your token at <a href="https://mapbox.com/" target="_blank" rel="noopener noreferrer" className="text-primary hover:underline">mapbox.com</a>
        </p>
        <div className="flex gap-2 w-full max-w-md">
          <Input
            placeholder="Mapbox public token (pk.eyJ1...)"
            value={mapboxToken}
            onChange={(e) => setMapboxToken(e.target.value)}
            className="flex-1"
          />
          <Button onClick={() => setMapboxToken(mapboxToken)} disabled={!mapboxToken}>
            Load Map
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="relative">
      <div ref={mapContainer} className="h-[400px] rounded-lg shadow-lg" />
      <div className="absolute top-2 left-2 bg-background/90 backdrop-blur-sm rounded-lg px-3 py-2 shadow-lg">
        <p className="text-sm font-medium">
          {restaurants.length} restaurant{restaurants.length !== 1 ? 's' : ''} found
        </p>
      </div>
      
      {selectedRestaurant && (
        <div className="absolute bottom-4 left-4 right-4 bg-background rounded-lg shadow-lg p-1 max-w-sm">
          <RestaurantCard restaurant={selectedRestaurant} />
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setSelectedRestaurant(null)}
            className="absolute top-2 right-2 h-6 w-6 p-0"
          >
            ×
          </Button>
        </div>
      )}
    </div>
  );
};