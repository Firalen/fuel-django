"""
Django unit tests for the Fuel Route Optimization API.
Run with: python manage.py test
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from unittest.mock import patch, MagicMock
from .services import haversine_distance, load_fuel_stations


class RouteOptimizationAPITests(TestCase):
    """Test cases for the route optimization API endpoint."""
    
    def setUp(self):
        """Set up test client."""
        self.client = APIClient()
        self.url = reverse('route-optimization')
    
    def test_missing_parameters(self):
        """Test API with missing required parameters."""
        # Missing both parameters
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.json())
        
        # Missing start parameter
        response = self.client.get(self.url, {'finish': '40.7128,-74.0060'})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # Missing finish parameter
        response = self.client.get(self.url, {'start': '40.7128,-74.0060'})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_invalid_coordinates(self):
        """Test API with invalid coordinate format."""
        # Invalid format
        response = self.client.get(self.url, {
            'start': 'invalid',
            'finish': '40.7128,-74.0060'
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    @patch('fuel_optimizer.services.get_route_from_api')
    @patch('fuel_optimizer.services.load_fuel_stations')
    def test_successful_route_optimization(self, mock_load_stations, mock_get_route):
        """Test successful route optimization."""
        # Mock route data
        mock_get_route.return_value = {
            'geometry': {
                'type': 'LineString',
                'coordinates': [[-74.0060, 40.7128], [-118.2437, 34.0522]]
            },
            'distance': 4488000,  # meters
            'summary': {'distance': 4488000}
        }
        
        # Mock fuel stations
        mock_load_stations.return_value = [
            {
                'name': 'Test Station',
                'latitude': 40.7128,
                'longitude': -74.0060,
                'price_per_gallon': 3.50
            }
        ]
        
        response = self.client.get(self.url, {
            'start': '40.7128,-74.0060',
            'finish': '34.0522,-118.2437'
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        
        # Check response structure
        self.assertIn('route', data)
        self.assertIn('fuel_stops', data)
        self.assertIn('total_fuel_cost', data)
        self.assertIn('total_gallons', data)
        self.assertIn('vehicle_specs', data)
        
        # Check route data
        self.assertIn('geometry', data['route'])
        self.assertIn('total_distance_miles', data['route'])
        
        # Check vehicle specs
        self.assertEqual(data['vehicle_specs']['max_range_miles'], 500)
        self.assertEqual(data['vehicle_specs']['mpg'], 10)
    
    def test_custom_vehicle_specs(self):
        """Test API with custom vehicle specifications."""
        with patch('fuel_optimizer.services.get_route_from_api') as mock_get_route, \
             patch('fuel_optimizer.services.load_fuel_stations') as mock_load_stations:
            
            mock_get_route.return_value = {
                'geometry': {
                    'type': 'LineString',
                    'coordinates': [[-74.0060, 40.7128], [-118.2437, 34.0522]]
                },
                'distance': 4488000,
                'summary': {'distance': 4488000}
            }
            
            mock_load_stations.return_value = [
                {
                    'name': 'Test Station',
                    'latitude': 40.7128,
                    'longitude': -74.0060,
                    'price_per_gallon': 3.50
                }
            ]
            
            response = self.client.get(self.url, {
                'start': '40.7128,-74.0060',
                'finish': '34.0522,-118.2437',
                'max_range': '400',
                'mpg': '12'
            })
            
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            data = response.json()
            self.assertEqual(data['vehicle_specs']['max_range_miles'], 400)
            self.assertEqual(data['vehicle_specs']['mpg'], 12)
    
    def test_short_route_no_fuel_stops(self):
        """Test short route that doesn't require fuel stops."""
        with patch('fuel_optimizer.services.get_route_from_api') as mock_get_route, \
             patch('fuel_optimizer.services.load_fuel_stations') as mock_load_stations:
            
            # Short route (10 miles)
            mock_get_route.return_value = {
                'geometry': {
                    'type': 'LineString',
                    'coordinates': [[-74.0060, 40.7128], [-73.9851, 40.7589]]
                },
                'distance': 16093,  # ~10 miles in meters
                'summary': {'distance': 16093}
            }
            
            mock_load_stations.return_value = [
                {
                    'name': 'Test Station',
                    'latitude': 40.7128,
                    'longitude': -74.0060,
                    'price_per_gallon': 3.50
                }
            ]
            
            response = self.client.get(self.url, {
                'start': '40.7128,-74.0060',
                'finish': '40.7589,-73.9851'
            })
            
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            data = response.json()
            # Short routes may not need fuel stops
            self.assertIsInstance(data['fuel_stops'], list)


class ServicesTests(TestCase):
    """Test cases for service functions."""
    
    def test_haversine_distance(self):
        """Test haversine distance calculation."""
        # Distance between NYC and LA (approximately 2789 miles)
        nyc_lat, nyc_lon = 40.7128, -74.0060
        la_lat, la_lon = 34.0522, -118.2437
        
        distance = haversine_distance(nyc_lat, nyc_lon, la_lat, la_lon)
        
        # Should be approximately 2789 miles (allow 5% tolerance)
        self.assertGreater(distance, 2600)
        self.assertLess(distance, 3000)
        
        # Same point should be 0
        same_point = haversine_distance(nyc_lat, nyc_lon, nyc_lat, nyc_lon)
        self.assertAlmostEqual(same_point, 0, places=2)
    
    def test_load_fuel_stations(self):
        """Test loading fuel stations from CSV."""
        stations = load_fuel_stations()
        
        # Should return at least one station (or default)
        self.assertGreater(len(stations), 0)
        
        # Check station structure
        if stations:
            station = stations[0]
            self.assertIn('name', station)
            self.assertIn('latitude', station)
            self.assertIn('longitude', station)
            self.assertIn('price_per_gallon', station)
            
            # Check data types
            self.assertIsInstance(station['name'], str)
            self.assertIsInstance(station['latitude'], float)
            self.assertIsInstance(station['longitude'], float)
            self.assertIsInstance(station['price_per_gallon'], float)
            
            # Check valid ranges
            self.assertGreaterEqual(station['latitude'], -90)
            self.assertLessEqual(station['latitude'], 90)
            self.assertGreaterEqual(station['longitude'], -180)
            self.assertLessEqual(station['longitude'], 180)
            self.assertGreater(station['price_per_gallon'], 0)

