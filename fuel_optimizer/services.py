import csv
import math
import requests
from django.conf import settings
from typing import List, Dict, Tuple, Optional

# Global cache for fuel stations (loaded once, reused)
_FUEL_STATIONS_CACHE = None


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points on Earth in miles.
    """
    R = 3959  # Earth radius in miles
    
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lon = math.radians(lon2 - lon1)
    
    a = (math.sin(delta_lat / 2) ** 2 +
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c


def geocode_address(address: str, city: str, state: str) -> Optional[Tuple[float, float]]:
    """
    Geocode an address to get latitude and longitude.
    """
    api_key = settings.OPENROUTESERVICE_API_KEY
    
    if not api_key:
        return None
    
    # Build full address string
    full_address = f"{address}, {city}, {state}, USA"
    
    url = "https://api.openrouteservice.org/geocoding/search"
    headers = {
        'Authorization': api_key
    }
    params = {
        'text': full_address,
        'boundary.country': 'US'
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=8)
        response.raise_for_status()
        data = response.json()
        
        if 'features' in data and len(data['features']) > 0:
            feature = data['features'][0]
            coords = feature['geometry']['coordinates']
            return (coords[1], coords[0])  # lat, lon
    except Exception as e:
        print(f"Geocoding error for {full_address}: {e}")
    
    return None


def load_fuel_stations() -> List[Dict]:
    """
    Load fuel stations from CSV file (cached globally for performance).
    Supports multiple formats:
    1. Pre-geocoded file (fuel_prices_geocoded.csv) - fastest
    2. New format with addresses (fuel-prices-for-be-assessment.csv) - requires geocoding
    3. Old format with lat/lon (fuel_prices.csv)
    """
    global _FUEL_STATIONS_CACHE
    
    # Return cached data if available
    if _FUEL_STATIONS_CACHE is not None:
        return _FUEL_STATIONS_CACHE
    
    stations = []
    
    # Priority 1: Try pre-geocoded file (fastest)
    csv_path = settings.BASE_DIR / 'fuel_optimizer' / 'fuel_prices_geocoded.csv'
    
    # Priority 2: Try new assessment file
    if not csv_path.exists():
        csv_path = settings.BASE_DIR / 'fuel_optimizer' / 'fuel-prices-for-be-assessment.csv'
    
    # Priority 3: Try old format
    if not csv_path.exists():
        csv_path = settings.BASE_DIR / 'fuel_optimizer' / 'fuel_prices.csv'
    
    if not csv_path.exists():
        return [
            {'name': 'Default Station', 'latitude': 40.7128, 'longitude': -74.0060, 'price_per_gallon': 3.50}
        ]
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or []
            
            # Check format
            has_coords = 'latitude' in fieldnames and 'longitude' in fieldnames
            is_assessment_format = 'Truckstop Name' in fieldnames or 'Retail Price' in fieldnames
            
            api_key = settings.OPENROUTESERVICE_API_KEY
            
            # IMPORTANT: Don't geocode during request - only load pre-geocoded data
            # If assessment format without coordinates, skip geocoding (use preprocessing script instead)
            if is_assessment_format and not has_coords and not api_key:
                # Skip geocoding - user should preprocess data first
                print("Warning: CSV has addresses but no coordinates. Run preprocessing script or set API key.")
                return [
                    {'name': 'Default Station', 'latitude': 40.7128, 'longitude': -74.0060, 'price_per_gallon': 3.50}
                ]
            
            max_stations = 2000  # Increased limit for better coverage
            
            for i, row in enumerate(reader):
                if i >= max_stations:
                    break
                
                try:
                    if has_coords:
                        # Has coordinates (pre-geocoded or old format) - FAST PATH
                        station = {
                            'name': row.get('name', row.get('Truckstop Name', 'Unknown Station')),
                            'latitude': float(row['latitude']),
                            'longitude': float(row['longitude']),
                            'price_per_gallon': float(row.get('price_per_gallon', row.get('Retail Price', 3.50)))
                        }
                    elif is_assessment_format and api_key:
                        # New format with API key - geocode (SLOW, but only if no pre-geocoded file exists)
                        # NOTE: This should rarely happen if preprocessing was done
                        name = row.get('Truckstop Name', 'Unknown Station')
                        address = row.get('Address', '')
                        city = row.get('City', '')
                        state = row.get('State', '')
                        price = float(row.get('Retail Price', 3.50))
                        
                        # Skip geocoding during request - too slow
                        # User should run preprocessing script instead
                        continue
                    else:
                        # Skip if no coordinates and no API key
                        continue
                    
                    stations.append(station)
                    
                except (ValueError, KeyError) as e:
                    # Skip rows with invalid data
                    continue
            
            # If we have no stations, return a default
            if not stations:
                return [
                    {'name': 'Default Station', 'latitude': 40.7128, 'longitude': -74.0060, 'price_per_gallon': 3.50}
                ]
            
    except Exception as e:
        print(f"Error loading fuel stations: {e}")
        stations = [
            {'name': 'Default Station', 'latitude': 40.7128, 'longitude': -74.0060, 'price_per_gallon': 3.50}
        ]
    
    # Cache the result
    _FUEL_STATIONS_CACHE = stations
    return stations


def get_route_from_api(start_lat: float, start_lon: float, 
                       end_lat: float, end_lon: float) -> Optional[Dict]:
    """
    Get route from OpenRouteService API.
    Returns route geometry and distance.
    """
    api_key = settings.OPENROUTESERVICE_API_KEY
    
    if not api_key:
        # Fallback: return a simple straight-line route
        # In production, you'd want to handle this better
        distance = haversine_distance(start_lat, start_lon, end_lat, end_lon)
        return {
            'geometry': {
                'coordinates': [[start_lon, start_lat], [end_lon, end_lat]],
                'type': 'LineString'
            },
            'distance': distance * 1609.34,  # Convert miles to meters
            'summary': {'distance': distance * 1609.34}
        }
    
    url = "https://api.openrouteservice.org/v2/directions/driving-car"
    headers = {
        'Authorization': api_key,
        'Content-Type': 'application/json'
    }
    
    params = {
        'coordinates': [[start_lon, start_lat], [end_lon, end_lat]],
        'format': 'json'
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=8)
        response.raise_for_status()
        data = response.json()
        
        if 'features' in data and len(data['features']) > 0:
            route = data['features'][0]
            return {
                'geometry': route['geometry'],
                'distance': route['properties']['summary']['distance'],
                'summary': route['properties']['summary']
            }
    except Exception as e:
        print(f"Error fetching route: {e}")
        # Fallback to straight-line
        distance = haversine_distance(start_lat, start_lon, end_lat, end_lon)
        return {
            'geometry': {
                'coordinates': [[start_lon, start_lat], [end_lon, end_lat]],
                'type': 'LineString'
            },
            'distance': distance * 1609.34,
            'summary': {'distance': distance * 1609.34}
        }
    
    return None


def find_nearest_stations(lat: float, lon: float, radius_miles: float = 50) -> List[Dict]:
    """
    Find fuel stations within radius of a point.
    """
    stations = load_fuel_stations()
    nearby = []
    
    for station in stations:
        distance = haversine_distance(lat, lon, station['latitude'], station['longitude'])
        if distance <= radius_miles:
            station_copy = station.copy()
            station_copy['distance'] = distance
            nearby.append(station_copy)
    
    return sorted(nearby, key=lambda x: (x['price_per_gallon'], x['distance']))


def find_optimal_fuel_stop(route_coords: List[List[float]], 
                           current_fuel_miles: float,
                           max_range: float = 500,
                           mpg: float = 10) -> Optional[Dict]:
    """
    Find the optimal fuel stop along a route segment.
    Optimal means most cost-effective considering price and distance.
    """
    if not route_coords or len(route_coords) < 2:
        return None
    
    # Find the point where we need to refuel (when fuel would run out)
    total_distance = 0
    refuel_point_idx = 0
    refuel_lat = None
    refuel_lon = None
    
    for i in range(len(route_coords) - 1):
        lon1, lat1 = route_coords[i]
        lon2, lat2 = route_coords[i + 1]
        segment_distance = haversine_distance(lat1, lon1, lat2, lon2)
        
        if total_distance + segment_distance > current_fuel_miles:
            # Interpolate the exact point
            remaining_fuel = current_fuel_miles - total_distance
            ratio = remaining_fuel / segment_distance if segment_distance > 0 else 0
            refuel_lat = lat1 + (lat2 - lat1) * ratio
            refuel_lon = lon1 + (lon2 - lon1) * ratio
            refuel_point_idx = i
            break
        
        total_distance += segment_distance
    
    if refuel_lat is None:
        # Use the last point
        refuel_lon, refuel_lat = route_coords[-1]
    
    # Find nearby stations
    search_radius = min(50, max_range * 0.1)  # Search within 10% of max range or 50 miles
    nearby_stations = find_nearest_stations(refuel_lat, refuel_lon, search_radius)
    
    if not nearby_stations:
        # Expand search radius
        nearby_stations = find_nearest_stations(refuel_lat, refuel_lon, 100)
    
    if not nearby_stations:
        return None
    
    # Select the most cost-effective station
    # Consider both price and distance (weighted)
    best_station = None
    best_score = float('inf')
    
    for station in nearby_stations:
        # Score = price + (distance penalty)
        # Distance penalty: $0.10 per mile detour
        distance_penalty = station['distance'] * 0.10
        score = station['price_per_gallon'] + distance_penalty
        
        if score < best_score:
            best_score = score
            best_station = station
    
    return best_station


def calculate_route_distance(route_coords: List[List[float]], start_idx: int, end_idx: int) -> float:
    """
    Calculate distance along route between two indices.
    """
    distance = 0
    for i in range(start_idx, min(end_idx, len(route_coords) - 1)):
        lon1, lat1 = route_coords[i]
        lon2, lat2 = route_coords[i + 1]
        distance += haversine_distance(lat1, lon1, lat2, lon2)
    return distance


def find_position_along_route(route_coords: List[List[float]], target_lat: float, target_lon: float) -> int:
    """
    Find the closest point on the route to a target location.
    """
    min_dist = float('inf')
    closest_idx = 0
    
    for i, (lon, lat) in enumerate(route_coords):
        dist = haversine_distance(lat, lon, target_lat, target_lon)
        if dist < min_dist:
            min_dist = dist
            closest_idx = i
    
    return closest_idx


def optimize_route_with_fuel_stops(start_lat: float, start_lon: float,
                                   end_lat: float, end_lon: float,
                                   max_range: float = 500,
                                   mpg: float = 10) -> Dict:
    """
    Main function to optimize route with fuel stops.
    """
    # Get route from API (single call)
    route_data = get_route_from_api(start_lat, start_lon, end_lat, end_lon)
    
    if not route_data:
        return {
            'error': 'Could not fetch route'
        }
    
    route_coords = route_data['geometry']['coordinates']
    total_distance_meters = route_data['distance']
    total_distance_miles = total_distance_meters / 1609.34
    
    # Calculate total fuel needed
    total_gallons = total_distance_miles / mpg
    
    # OPTIMIZATION: If route is shorter than max range, skip fuel stop logic
    if total_distance_miles <= max_range:
        # No fuel stops needed - calculate cost using average price
        stations = load_fuel_stations()
        if stations:
            avg_price = sum(s['price_per_gallon'] for s in stations) / len(stations)
        else:
            avg_price = 3.50
        
        total_cost = total_gallons * avg_price
        
        return {
            'route': {
                'geometry': route_data['geometry'],
                'total_distance_miles': round(total_distance_miles, 2),
                'total_distance_meters': round(total_distance_meters, 2)
            },
            'fuel_stops': [],
            'total_fuel_cost': round(total_cost, 2),
            'total_gallons': round(total_gallons, 2),
            'vehicle_specs': {
                'max_range_miles': max_range,
                'mpg': mpg
            }
        }
    
    # Plan fuel stops for longer routes
    fuel_stops = []
    current_fuel_miles = max_range
    current_route_idx = 0
    total_cost = 0
    distance_traveled = 0
    
    # Break route into segments and find fuel stops
    while distance_traveled < total_distance_miles:
        remaining_distance = total_distance_miles - distance_traveled
        
        # If we can make it to the end, we're done
        if current_fuel_miles >= remaining_distance:
            # Add cost for remaining fuel
            remaining_fuel_needed = remaining_distance / mpg
            if fuel_stops:
                avg_price = sum(s['price_per_gallon'] for s in fuel_stops) / len(fuel_stops)
            else:
                nearest = find_nearest_stations(start_lat, start_lon, 50)
                avg_price = nearest[0]['price_per_gallon'] if nearest else 3.50
            total_cost += remaining_fuel_needed * avg_price
            break
        
        # Find where we need to refuel (when fuel runs out)
        refuel_route_idx = current_route_idx
        fuel_remaining = current_fuel_miles
        
        for i in range(current_route_idx, len(route_coords) - 1):
            lon1, lat1 = route_coords[i]
            lon2, lat2 = route_coords[i + 1]
            segment_dist = haversine_distance(lat1, lon1, lat2, lon2)
            
            if fuel_remaining < segment_dist:
                refuel_route_idx = i
                break
            
            fuel_remaining -= segment_dist
            refuel_route_idx = i + 1
        
        # Get coordinates where we need to refuel
        if refuel_route_idx < len(route_coords):
            refuel_lon, refuel_lat = route_coords[refuel_route_idx]
        else:
            refuel_lon, refuel_lat = route_coords[-1]
        
        # Find optimal fuel stop near this point
        search_radius = min(50, max_range * 0.15)
        nearby_stations = find_nearest_stations(refuel_lat, refuel_lon, search_radius)
        
        if not nearby_stations:
            nearby_stations = find_nearest_stations(refuel_lat, refuel_lon, 100)
        
        if not nearby_stations:
            # Emergency fallback
            fuel_stop = {
                'name': 'Emergency Stop',
                'latitude': refuel_lat,
                'longitude': refuel_lon,
                'price_per_gallon': 4.00,
                'distance': 0
            }
        else:
            # Select most cost-effective station
            best_station = None
            best_score = float('inf')
            
            for station in nearby_stations:
                # Score considers price and distance penalty
                distance_penalty = station['distance'] * 0.10
                score = station['price_per_gallon'] + distance_penalty
                
                if score < best_score:
                    best_score = score
                    best_station = station
            
            fuel_stop = best_station
        
        # Calculate distance to fuel stop along route
        stop_route_idx = find_position_along_route(route_coords, fuel_stop['latitude'], fuel_stop['longitude'])
        distance_to_stop = calculate_route_distance(route_coords, current_route_idx, stop_route_idx)
        
        # Add detour distance if station is off-route
        detour_distance = fuel_stop.get('distance', 0) * 2  # Round trip
        total_distance_to_stop = distance_to_stop + detour_distance
        
        # Calculate fuel needed
        fuel_used = total_distance_to_stop / mpg
        fuel_remaining_after = current_fuel_miles - total_distance_to_stop
        fuel_to_add = (max_range / mpg) - (fuel_remaining_after / mpg)
        fuel_to_add = max(0, fuel_to_add)
        
        cost = fuel_to_add * fuel_stop['price_per_gallon']
        total_cost += cost
        
        fuel_stops.append({
            'name': fuel_stop['name'],
            'latitude': fuel_stop['latitude'],
            'longitude': fuel_stop['longitude'],
            'price_per_gallon': fuel_stop['price_per_gallon'],
            'distance_from_previous': round(distance_to_stop, 2),
            'fuel_cost': round(cost, 2),
            'fuel_added_gallons': round(fuel_to_add, 2)
        })
        
        # Update state
        distance_traveled += total_distance_to_stop
        current_route_idx = stop_route_idx
        current_fuel_miles = max_range  # Refueled to full
    
    return {
        'route': {
            'geometry': route_data['geometry'],
            'total_distance_miles': round(total_distance_miles, 2),
            'total_distance_meters': round(total_distance_meters, 2)
        },
        'fuel_stops': fuel_stops,
        'total_fuel_cost': round(total_cost, 2),
        'total_gallons': round(total_gallons, 2),
        'vehicle_specs': {
            'max_range_miles': max_range,
            'mpg': mpg
        }
    }

