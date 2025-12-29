"""
Preprocessing script to geocode fuel station addresses and create a file with coordinates.
Run this once to geocode all addresses, then the API will load faster.

Usage:
    python manage.py shell
    >>> from fuel_optimizer.preprocess_fuel_data import preprocess_fuel_data
    >>> preprocess_fuel_data()
    
Or run directly:
    python -c "import os, django; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fuel_api.settings'); django.setup(); from fuel_optimizer.preprocess_fuel_data import preprocess_fuel_data; preprocess_fuel_data()"
"""
import csv
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fuel_api.settings')
django.setup()

from django.conf import settings
import requests
from typing import Optional, Tuple


def geocode_address(address: str, city: str, state: str) -> Optional[Tuple[float, float]]:
    """Geocode an address to get latitude and longitude."""
    api_key = settings.OPENROUTESERVICE_API_KEY
    
    if not api_key:
        print("Warning: No OpenRouteService API key found. Cannot geocode addresses.")
        return None
    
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
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if 'features' in data and len(data['features']) > 0:
            feature = data['features'][0]
            coords = feature['geometry']['coordinates']
            return (coords[1], coords[0])  # lat, lon
    except Exception as e:
        print(f"Geocoding error for {full_address}: {e}")
    
    return None


def preprocess_fuel_data():
    """Preprocess fuel data by geocoding addresses and saving to a new file."""
    input_file = settings.BASE_DIR / 'fuel_optimizer' / 'fuel-prices-for-be-assessment.csv'
    output_file = settings.BASE_DIR / 'fuel_optimizer' / 'fuel_prices_geocoded.csv'
    
    if not input_file.exists():
        print(f"Error: Input file not found: {input_file}")
        return
    
    api_key = settings.OPENROUTESERVICE_API_KEY
    if not api_key:
        print("Error: OpenRouteService API key required. Set OPENROUTESERVICE_API_KEY in .env file")
        return
    
    geocode_cache = {}
    processed_count = 0
    skipped_count = 0
    error_count = 0
    
    print(f"Processing {input_file}...")
    print("This may take a while for large files...")
    
    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'w', encoding='utf-8', newline='') as outfile:
        
        reader = csv.DictReader(infile)
        writer = csv.DictWriter(outfile, fieldnames=[
            'name', 'latitude', 'longitude', 'price_per_gallon', 
            'address', 'city', 'state', 'truckstop_id'
        ])
        writer.writeheader()
        
        for i, row in enumerate(reader, 1):
            if i % 100 == 0:
                print(f"Processed {i} rows... (geocoded: {processed_count}, skipped: {skipped_count}, errors: {error_count})")
            
            try:
                name = row.get('Truckstop Name', 'Unknown Station')
                address = row.get('Address', '')
                city = row.get('City', '')
                state = row.get('State', '')
                price = float(row.get('Retail Price', 3.50))
                truckstop_id = row.get('OPIS Truckstop ID', '')
                
                # Create cache key
                cache_key = f"{address}, {city}, {state}".strip()
                
                # Check cache
                if cache_key in geocode_cache:
                    lat, lon = geocode_cache[cache_key]
                else:
                    # Geocode
                    coords = geocode_address(address, city, state)
                    if coords:
                        lat, lon = coords
                        geocode_cache[cache_key] = (lat, lon)
                    else:
                        skipped_count += 1
                        continue
                
                writer.writerow({
                    'name': name,
                    'latitude': lat,
                    'longitude': lon,
                    'price_per_gallon': price,
                    'address': address,
                    'city': city,
                    'state': state,
                    'truckstop_id': truckstop_id
                })
                processed_count += 1
                
            except Exception as e:
                error_count += 1
                if error_count <= 10:  # Only print first 10 errors
                    print(f"Error processing row {i}: {e}")
    
    print(f"\nProcessing complete!")
    print(f"  Processed: {processed_count}")
    print(f"  Skipped: {skipped_count}")
    print(f"  Errors: {error_count}")
    print(f"  Output file: {output_file}")
    print(f"\nThe API will now use the geocoded file for faster loading.")


if __name__ == '__main__':
    preprocess_fuel_data()

