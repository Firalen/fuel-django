from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services import optimize_route_with_fuel_stops
import requests
from django.conf import settings


class RouteOptimizationView(APIView):
    """
    API endpoint to optimize route with fuel stops.
    
    Query parameters:
    - start: Starting location (address or "lat,lon")
    - finish: Destination location (address or "lat,lon")
    - max_range: Maximum vehicle range in miles (default: 500)
    - mpg: Miles per gallon (default: 10)
    """
    
    def get(self, request):
        start = request.query_params.get('start')
        finish = request.query_params.get('finish')
        max_range = float(request.query_params.get('max_range', 500))
        mpg = float(request.query_params.get('mpg', 10))
        
        if not start or not finish:
            return Response(
                {'error': 'Both "start" and "finish" parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Parse coordinates or geocode addresses
        start_coords = self._parse_location(start)
        finish_coords = self._parse_location(finish)
        
        if not start_coords or not finish_coords:
            return Response(
                {'error': 'Could not parse start or finish location. Use format "lat,lon" or address'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        start_lat, start_lon = start_coords
        finish_lat, finish_lon = finish_coords
        
        # Optimize route
        result = optimize_route_with_fuel_stops(
            start_lat, start_lon,
            finish_lat, finish_lon,
            max_range=max_range,
            mpg=mpg
        )
        
        if 'error' in result:
            return Response(result, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response(result, status=status.HTTP_200_OK)
    
    def _parse_location(self, location: str) -> tuple:
        """
        Parse location string. Can be "lat,lon" or an address.
        """
        # Try parsing as coordinates first
        if ',' in location:
            try:
                parts = location.split(',')
                if len(parts) == 2:
                    lat = float(parts[0].strip())
                    lon = float(parts[1].strip())
                    return (lat, lon)
            except ValueError:
                pass
        
        # Try geocoding using OpenRouteService
        return self._geocode_address(location)
    
    def _geocode_address(self, address: str) -> tuple:
        """
        Geocode an address using OpenRouteService Geocoding API.
        """
        api_key = settings.OPENROUTESERVICE_API_KEY
        
        if not api_key:
            return None
        
        url = "https://api.openrouteservice.org/geocoding/search"
        headers = {
            'Authorization': api_key
        }
        params = {
            'text': address,
            'boundary.country': 'US'  # Limit to USA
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
            print(f"Geocoding error: {e}")
        
        return None

