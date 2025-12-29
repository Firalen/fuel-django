# Quick Setup Guide

## Installation Steps

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run database migrations:**
   ```bash
   python manage.py migrate
   ```

3. **Start the development server:**
   ```bash
   python manage.py runserver
   ```

4. **Test the API:**
   - Open Postman and import `postman_collection.json`
   - Or use curl:
     ```bash
     curl "http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437"
     ```
   - Or run the test script:
     ```bash
     python test_api.py
     ```

## Optional: OpenRouteService API Key

For better routing and address geocoding support:

1. Sign up for a free API key at https://openrouteservice.org/
2. Create a `.env` file in the project root:
   ```
   OPENROUTESERVICE_API_KEY=your_api_key_here
   ```
3. The API will work without a key but with limited functionality (straight-line routes only)

### Preprocessing Fuel Data (Recommended)

If your fuel prices CSV has addresses instead of coordinates, preprocess it once:

```bash
python -c "import os, django; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fuel_api.settings'); django.setup(); from fuel_optimizer.preprocess_fuel_data import preprocess_fuel_data; preprocess_fuel_data()"
```

This creates a geocoded file (`fuel_prices_geocoded.csv`) that loads much faster than geocoding on every request.

## API Endpoint

**URL:** `GET /api/route/`

**Parameters:**
- `start` (required): Starting location as "lat,lon" or address
- `finish` (required): Destination as "lat,lon" or address  
- `max_range` (optional): Vehicle range in miles (default: 500)
- `mpg` (optional): Miles per gallon (default: 10)

**Example:**
```
http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437
```

## Response Format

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

