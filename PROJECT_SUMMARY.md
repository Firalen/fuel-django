# Fuel Route Optimization API - Project Summary

## Overview

This Django REST API optimizes routes with cost-effective fuel stops based on fuel prices and vehicle specifications. It takes start and finish locations within the USA and returns an optimized route with fuel stops, total fuel cost, and route geometry for mapping.

## Key Features

✅ **Route Optimization**: Uses OpenRouteService API (free tier) for accurate routing  
✅ **Fuel Stop Optimization**: Finds cost-effective fuel stations along the route  
✅ **Configurable Vehicle Specs**: Supports custom max range (default: 500 miles) and MPG (default: 10)  
✅ **Multiple Fuel Stops**: Handles routes requiring multiple refueling stops  
✅ **Cost Calculation**: Calculates total fuel cost based on prices and consumption  
✅ **Fast Performance**: Single API call to routing service, efficient algorithms  
✅ **Address Geocoding**: Supports both coordinates and addresses (with API key)

## Project Structure

```
fuel-django/
├── fuel_api/              # Django project settings
│   ├── settings.py        # Configuration
│   └── urls.py           # URL routing
├── fuel_optimizer/        # Main application
│   ├── views.py          # API endpoint
│   ├── services.py       # Core optimization logic
│   ├── urls.py           # App URL patterns
│   └── fuel_prices.csv   # Fuel station data
├── manage.py             # Django management script
├── requirements.txt      # Python dependencies
├── README.md             # Full documentation
├── SETUP.md              # Quick setup guide
├── postman_collection.json  # Postman test collection
└── test_api.py          # Python test script
```

## Algorithm Details

### Fuel Optimization Strategy

1. **Route Fetching**: Single call to OpenRouteService API to get route geometry and distance
2. **Segment Planning**: Breaks route into segments based on vehicle range (500 miles)
3. **Station Selection**: For each segment:
   - Identifies where fuel will run out
   - Searches for nearby stations within reasonable radius
   - Selects most cost-effective station (price + distance penalty)
4. **Cost Calculation**: 
   - Calculates fuel needed for each segment
   - Applies station-specific prices
   - Sums total cost for entire journey

### Performance Optimizations

- **Single API Call**: Only one call to routing API per request
- **Efficient Search**: Haversine distance calculations for nearby stations
- **Cached Data**: Fuel prices loaded once per request
- **Smart Selection**: Weighted scoring (price + distance penalty) for optimal stops

## API Usage

### Endpoint
`GET /api/route/`

### Parameters
- `start` (required): Starting location - "lat,lon" or address
- `finish` (required): Destination - "lat,lon" or address
- `max_range` (optional): Vehicle range in miles (default: 500)
- `mpg` (optional): Miles per gallon (default: 10)

### Example Request
```
GET http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437
```

### Example Response
```json
{
  "route": {
    "geometry": {
      "type": "LineString",
      "coordinates": [[-74.0060, 40.7128], [-118.2437, 34.0522]]
    },
    "total_distance_miles": 2789.45,
    "total_distance_meters": 4488000
  },
  "fuel_stops": [
    {
      "name": "Shell Station",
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

## Testing

### Using Postman
1. Import `postman_collection.json` into Postman
2. Start Django server: `python manage.py runserver`
3. Run the collection requests

### Using Python Script
```bash
python test_api.py
```

### Using curl
```bash
curl "http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437"
```

## Requirements Met

✅ Built with latest stable Django (5.0.1)  
✅ Takes start and finish locations within USA  
✅ Returns route map (geometry in GeoJSON format)  
✅ Returns optimal fuel stop locations (cost-effective)  
✅ Handles 500-mile max range (configurable)  
✅ Supports multiple fuel stops for long routes  
✅ Returns total money spent on fuel  
✅ Uses 10 MPG assumption (configurable)  
✅ Uses fuel prices from CSV file  
✅ Uses free routing API (OpenRouteService)  
✅ Fast API response (single routing API call)  
✅ Minimized API calls (1 call ideal, fallback available)

## Next Steps for Demo

1. **Set up the project** following SETUP.md
2. **Get OpenRouteService API key** (optional but recommended) from https://openrouteservice.org/
3. **Start the server**: `python manage.py runserver`
4. **Test with Postman** using the provided collection
5. **Create Loom video** (5 minutes max) demonstrating:
   - API calls using Postman
   - Quick code overview
   - Response examples

## Notes

- The API works without an OpenRouteService API key but will use straight-line routes
- Fuel prices can be updated in `fuel_optimizer/fuel_prices.csv`
- The algorithm optimizes for cost-effectiveness, balancing fuel price and distance
- All locations must be within the USA (enforced in geocoding)

## Technical Stack

- **Django 5.0.1**: Web framework
- **Django REST Framework 3.14.0**: API framework
- **OpenRouteService**: Free routing and geocoding API
- **Python 3.8+**: Programming language

