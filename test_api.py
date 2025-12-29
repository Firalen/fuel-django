"""
Simple test script for the Fuel Route Optimization API.
Run this after starting the Django server.
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/route/"

def test_route_optimization():
    """Test the route optimization endpoint."""
    
    # Test 1: Long route (NYC to LA)
    print("Test 1: NYC to Los Angeles")
    print("-" * 50)
    params = {
        'start': '40.7128,-74.0060',  # New York, NY
        'finish': '34.0522,-118.2437',  # Los Angeles, CA
    }
    
    response = requests.get(BASE_URL, params=params)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Total Distance: {data['route']['total_distance_miles']} miles")
        print(f"Total Fuel Cost: ${data['total_fuel_cost']}")
        print(f"Total Gallons: {data['total_gallons']}")
        print(f"Number of Fuel Stops: {len(data['fuel_stops'])}")
        for i, stop in enumerate(data['fuel_stops'], 1):
            print(f"  Stop {i}: {stop['name']} - ${stop['price_per_gallon']}/gal - Cost: ${stop['fuel_cost']}")
    else:
        print(f"Error: {response.text}")
    
    print("\n")
    
    # Test 2: Short route (within NYC)
    print("Test 2: Short route within NYC")
    print("-" * 50)
    params = {
        'start': '40.7128,-74.0060',  # New York, NY
        'finish': '40.7589,-73.9851',  # Times Square
    }
    
    response = requests.get(BASE_URL, params=params)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Total Distance: {data['route']['total_distance_miles']} miles")
        print(f"Total Fuel Cost: ${data['total_fuel_cost']}")
        print(f"Number of Fuel Stops: {len(data['fuel_stops'])}")
    else:
        print(f"Error: {response.text}")
    
    print("\n")
    
    # Test 3: Custom vehicle specs
    print("Test 3: Custom vehicle (400 mile range, 12 MPG)")
    print("-" * 50)
    params = {
        'start': '40.7128,-74.0060',
        'finish': '34.0522,-118.2437',
        'max_range': '400',
        'mpg': '12'
    }
    
    response = requests.get(BASE_URL, params=params)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Total Distance: {data['route']['total_distance_miles']} miles")
        print(f"Total Fuel Cost: ${data['total_fuel_cost']}")
        print(f"Vehicle Specs: {data['vehicle_specs']}")
        print(f"Number of Fuel Stops: {len(data['fuel_stops'])}")
    else:
        print(f"Error: {response.text}")

if __name__ == '__main__':
    print("Testing Fuel Route Optimization API")
    print("=" * 50)
    print("Make sure the Django server is running on http://localhost:8000")
    print("=" * 50)
    print("\n")
    
    try:
        test_route_optimization()
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the API. Make sure the Django server is running.")
    except Exception as e:
        print(f"Error: {e}")

