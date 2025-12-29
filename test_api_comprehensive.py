"""
Comprehensive test script for the Fuel Route Optimization API.
Run this after starting the Django server: python manage.py runserver
"""
import requests
import json
import sys
from datetime import datetime

BASE_URL = "http://localhost:8000/api/route/"

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    """Print a formatted header."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}\n")

def print_success(text):
    """Print success message."""
    print(f"{Colors.GREEN}✓ {text}{Colors.RESET}")

def print_error(text):
    """Print error message."""
    print(f"{Colors.RED}✗ {text}{Colors.RESET}")

def print_info(text):
    """Print info message."""
    print(f"{Colors.YELLOW}ℹ {text}{Colors.RESET}")

def test_endpoint(params, description, expected_status=200):
    """Test an API endpoint."""
    print(f"\n{Colors.BOLD}Test: {description}{Colors.RESET}")
    print(f"URL: {BASE_URL}")
    print(f"Params: {params}")
    
    try:
        response = requests.get(BASE_URL, params=params, timeout=30)
        
        if response.status_code == expected_status:
            print_success(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                required_keys = ['route', 'fuel_stops', 'total_fuel_cost', 'total_gallons', 'vehicle_specs']
                for key in required_keys:
                    if key in data:
                        print_success(f"  {key}: Present")
                    else:
                        print_error(f"  {key}: Missing")
                
                # Print key information
                if 'route' in data:
                    route = data['route']
                    print_info(f"  Total Distance: {route.get('total_distance_miles', 'N/A')} miles")
                
                print_info(f"  Total Fuel Cost: ${data.get('total_fuel_cost', 'N/A')}")
                print_info(f"  Total Gallons: {data.get('total_gallons', 'N/A')}")
                print_info(f"  Number of Fuel Stops: {len(data.get('fuel_stops', []))}")
                
                if data.get('fuel_stops'):
                    print(f"\n  {Colors.BOLD}Fuel Stops:{Colors.RESET}")
                    for i, stop in enumerate(data['fuel_stops'][:5], 1):  # Show first 5
                        print(f"    {i}. {stop.get('name', 'Unknown')} - "
                              f"${stop.get('price_per_gallon', 'N/A')}/gal - "
                              f"Cost: ${stop.get('fuel_cost', 'N/A')}")
                    if len(data['fuel_stops']) > 5:
                        print(f"    ... and {len(data['fuel_stops']) - 5} more")
                
                return True
            else:
                print_error(f"Response: {response.text}")
                return False
        else:
            print_error(f"Expected status {expected_status}, got {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error("Could not connect to the API. Make sure Django server is running.")
        return False
    except requests.exceptions.Timeout:
        print_error("Request timed out. The API might be slow or unresponsive.")
        return False
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        return False

def run_all_tests():
    """Run all test cases."""
    print_header("Fuel Route Optimization API - Comprehensive Tests")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Basic route with coordinates
    if test_endpoint(
        {'start': '40.7128,-74.0060', 'finish': '34.0522,-118.2437'},
        "NYC to Los Angeles (Long Route)",
        200
    ):
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Test 2: Short route
    if test_endpoint(
        {'start': '40.7128,-74.0060', 'finish': '40.7589,-73.9851'},
        "Short Route (NYC to Times Square)",
        200
    ):
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Test 3: Custom vehicle specs
    if test_endpoint(
        {
            'start': '40.7128,-74.0060',
            'finish': '34.0522,-118.2437',
            'max_range': '400',
            'mpg': '12'
        },
        "Custom Vehicle Specs (400mi range, 12 MPG)",
        200
    ):
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Test 4: Missing parameters (should fail)
    if test_endpoint(
        {'start': '40.7128,-74.0060'},
        "Missing Finish Parameter (Should Fail)",
        400
    ):
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Test 5: Invalid coordinates
    if test_endpoint(
        {'start': 'invalid', 'finish': '40.7128,-74.0060'},
        "Invalid Coordinates (Should Fail)",
        400
    ):
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Test 6: Another long route
    if test_endpoint(
        {'start': '29.7604,-95.3698', 'finish': '41.8781,-87.6298'},
        "Houston to Chicago",
        200
    ):
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Test 7: Very short range vehicle
    if test_endpoint(
        {
            'start': '40.7128,-74.0060',
            'finish': '34.0522,-118.2437',
            'max_range': '200',
            'mpg': '8'
        },
        "Low Range Vehicle (200mi range, 8 MPG)",
        200
    ):
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Summary
    print_header("Test Summary")
    print(f"{Colors.GREEN}Tests Passed: {tests_passed}{Colors.RESET}")
    print(f"{Colors.RED}Tests Failed: {tests_failed}{Colors.RESET}")
    print(f"Total Tests: {tests_passed + tests_failed}")
    
    if tests_failed == 0:
        print(f"\n{Colors.GREEN}{Colors.BOLD}All tests passed! ✓{Colors.RESET}")
        return 0
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}Some tests failed. Please check the errors above.{Colors.RESET}")
        return 1

if __name__ == '__main__':
    try:
        exit_code = run_all_tests()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Tests interrupted by user.{Colors.RESET}")
        sys.exit(1)
    except Exception as e:
        print_error(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

