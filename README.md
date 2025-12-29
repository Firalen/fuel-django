# Fuel Route Optimization API

A Django REST API that optimizes routes with cost-effective fuel stops based on fuel prices and vehicle specifications.

## Features

- Route optimization with fuel stops
- Cost-effective fuel station selection based on prices
- Supports vehicles with configurable range (default: 500 miles) and MPG (default: 10)
- Returns route geometry for mapping
- Calculates total fuel cost for the journey

## Setup

### Prerequisites

- Python 3.8+
- pip

### Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up Django:
```bash
python manage.py migrate
```

4. (Optional) Set up OpenRouteService API key:
   - Get a free API key from https://openrouteservice.org/
   - Create a `.env` file in the project root:
   ```
   OPENROUTESERVICE_API_KEY=your_api_key_here
   ```
   - Note: The API works without a key but with limited functionality (straight-line routes)

### Running the Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/route/`

## API Usage

### Endpoint

`GET /api/route/`

### Parameters

- `start` (required): Starting location. Can be:
  - Coordinates: `"40.7128,-74.0060"` (latitude,longitude)
  - Address: `"New York, NY"` (requires OpenRouteService API key)
- `finish` (required): Destination location (same format as start)
- `max_range` (optional): Maximum vehicle range in miles (default: 500)
- `mpg` (optional): Miles per gallon (default: 10)

### Example Request

```
GET http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437
```

Or with address:
```
GET http://localhost:8000/api/route/?start=New York, NY&finish=Los Angeles, CA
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
      "fuel_cost": 155.25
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

## Fuel Prices Data

Fuel prices are stored in `fuel_optimizer/fuel-prices-for-be-assessment.csv`. The file contains:
- Truckstop Name
- Address, City, State
- Retail Price

**Important**: If your CSV file has addresses instead of coordinates, you have two options:

1. **Preprocess the data (Recommended)**: Run the preprocessing script to geocode all addresses once:
   ```bash
   python -c "import os, django; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fuel_api.settings'); django.setup(); from fuel_optimizer.preprocess_fuel_data import preprocess_fuel_data; preprocess_fuel_data()"
   ```
   This creates `fuel_prices_geocoded.csv` with coordinates, making API responses much faster.

2. **On-the-fly geocoding**: The API will geocode addresses as needed, but this is slower and requires an OpenRouteService API key.

The API automatically detects the file format and handles it accordingly.

## Algorithm

The optimization algorithm:

1. Fetches the route from OpenRouteService (single API call)
2. Breaks the route into segments based on vehicle range (500 miles)
3. For each segment, finds the optimal fuel stop by:
   - Searching for stations within a reasonable radius
   - Selecting the most cost-effective station (considering both price and distance)
4. Calculates total fuel cost based on:
   - Fuel needed for each segment
   - Price at each fuel stop
   - Final segment to destination

## Performance

- Single call to routing API (OpenRouteService)
- Fast response time through efficient algorithms
- Cached fuel station data loaded once per request

## Testing

Test the API using Postman, curl, or any HTTP client:

```bash
curl "http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437"
```

## Notes

- The API uses OpenRouteService for routing (free tier available)
- Fuel prices are from the included CSV file
- The algorithm optimizes for cost-effectiveness, balancing fuel price and distance to station
- All locations must be within the USA

