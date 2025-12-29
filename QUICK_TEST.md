# Quick Test Guide

## 🚀 Fastest Way to Test

1. **Start the server** (Terminal 1):
   ```bash
   python manage.py runserver
   ```

2. **Run tests** (Terminal 2):
   ```bash
   python test_api_comprehensive.py
   ```

## 📋 Sample Test URLs

Copy and paste these into your browser or Postman:

### ✅ Basic Tests

1. **Long Route (NYC to LA)**
   ```
   http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437
   ```

2. **Short Route (NYC to Times Square)**
   ```
   http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=40.7589,-73.9851
   ```

3. **Custom Vehicle (400mi range, 12 MPG)**
   ```
   http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437&max_range=400&mpg=12
   ```

4. **Low Range Vehicle (200mi range, 8 MPG)**
   ```
   http://localhost:8000/api/route/?start=40.7128,-74.0060&finish=34.0522,-118.2437&max_range=200&mpg=8
   ```

### ❌ Error Tests

5. **Missing Parameter (Should Fail)**
   ```
   http://localhost:8000/api/route/?start=40.7128,-74.0060
   ```

6. **Invalid Coordinates (Should Fail)**
   ```
   http://localhost:8000/api/route/?start=invalid&finish=40.7128,-74.0060
   ```

## 🧪 Run All Tests

### Windows:
```bash
run_tests.bat
```

### Linux/Mac:
```bash
chmod +x run_tests.sh
./run_tests.sh
```

### Django Unit Tests:
```bash
python manage.py test
```

## ✅ What to Check

When testing, verify:

- ✅ Status code is 200 (for valid requests)
- ✅ Response has `route`, `fuel_stops`, `total_fuel_cost` fields
- ✅ `fuel_stops` array contains station details
- ✅ `total_fuel_cost` is a positive number
- ✅ Route geometry has coordinates
- ✅ Vehicle specs match your parameters

## 🐛 Common Issues

**Server not running?**
```bash
python manage.py runserver
```

**No fuel stations found?**
- Check if `fuel-prices-for-be-assessment.csv` exists
- Run preprocessing: See SETUP.md

**Slow response?**
- Preprocess fuel data (geocode addresses once)
- Check OpenRouteService API key

## 📊 Expected Results

- **Long route (NYC to LA):** 5-7 fuel stops, ~$900-1200 total cost
- **Short route:** 0-1 fuel stops, ~$1-5 total cost
- **Low range vehicle:** More fuel stops needed

