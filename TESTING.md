# Testing Guide

This guide explains how to test the Fuel Route Optimization API.

## Quick Start

1. **Start the Django server:**
   ```bash
   python manage.py runserver
   ```

2. **Run tests in a new terminal:**
   - **Comprehensive API tests:** `python test_api_comprehensive.py`
   - **Simple API tests:** `python test_api.py`
   - **Django unit tests:** `python manage.py test`

## Test Files

### 1. `test_api_comprehensive.py` (Recommended)
Comprehensive test script with colored output and detailed results.

**Features:**
- Multiple test scenarios
- Validates response structure
- Shows fuel stops and costs
- Color-coded output
- Test summary

**Run:**
```bash
python test_api_comprehensive.py
```

### 2. `test_api.py`
Simple test script with basic functionality.

**Run:**
```bash
python test_api.py
```

### 3. `fuel_optimizer/tests.py`
Django unit tests using Django's test framework.

**Run:**
```bash
python manage.py test
```

Or test specific app:
```bash
python manage.py test fuel_optimizer
```

## Manual Testing with curl

### Basic Route
```bash
curl "http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437"
```

### Custom Vehicle Specs
```bash
curl "http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437&max_range=400&mpg=12"
```

### Short Route
```bash
curl "http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=40.7589,-73.9851"
```

### Test Error Handling
```bash
# Missing parameters
curl "http://localhost:8000/api/route/?start=40.7128,-74.0060"

# Invalid coordinates
curl "http://localhost:8000/api/route/?start=invalid&finish=40.7128,-74.0060"
```

## Test Scenarios

### 1. Long Route (Requires Multiple Fuel Stops)
- **Start:** New York, NY (40.7128, -74.0060)
- **Finish:** Los Angeles, CA (34.0522, -118.2437)
- **Expected:** Multiple fuel stops, high total cost

### 2. Short Route (No Fuel Stops Needed)
- **Start:** New York, NY (40.7128, -74.0060)
- **Finish:** Times Square, NY (40.7589, -73.9851)
- **Expected:** No fuel stops or minimal stops

### 3. Custom Vehicle Specs
- **Range:** 400 miles
- **MPG:** 12
- **Expected:** Different number of stops than default

### 4. Low Range Vehicle
- **Range:** 200 miles
- **MPG:** 8
- **Expected:** More fuel stops required

## Expected Response Structure

```json
{
  "route": {
    "geometry": {
      "type": "LineString",
      "coordinates": [[lon, lat], ...]
    },
    "total_distance_miles": 2789.45,
    "total_distance_meters": 4488000
  },
  "fuel_stops": [
    {
      "name": "Station Name",
      "latitude": 40.7128,
      "longitude": -74.0060,
      "price_per_gallon": 3.45,
      "distance_from_previous": 450.2,
      "fuel_cost": 155.25,
      "fuel_added_gallons": 45.0
    }
  ],
  "total_fuel_cost": 961.25,
  "total_gallons": 278.95,
  "vehicle_specs": {
    "max_range_miles": 500,
    "mpg": 10
  }
}
```

## Common Issues

### Connection Error
**Error:** `Could not connect to the API`
**Solution:** Make sure Django server is running on `http://localhost:8000`

### Timeout Error
**Error:** `Request timed out`
**Solution:** 
- Check if OpenRouteService API key is set (if using geocoding)
- The API might be processing a large dataset

### No Fuel Stations Found
**Error:** Empty fuel_stops array or default station
**Solution:**
- Check if `fuel-prices-for-be-assessment.csv` exists
- Run preprocessing script if addresses need geocoding
- Check OpenRouteService API key for geocoding

### Invalid Coordinates
**Error:** `Could not parse start or finish location`
**Solution:** Use format `"lat,lon"` (e.g., `"40.7128,-74.0060"`)

## Performance Testing

To test API performance:

```bash
# Time a request
time curl "http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437"
```

Expected response time: < 5 seconds (with pre-geocoded data)

## Postman Testing

Import `postman_collection.json` into Postman for GUI testing.

1. Open Postman
2. Click Import
3. Select `postman_collection.json`
4. Run the collection

## Continuous Testing

For development, use Django's test runner with watch mode:

```bash
# Install watchdog (optional)
pip install watchdog

# Run tests on file changes (requires custom script)
python manage.py test --keepdb
```

