#!/bin/bash
# Quick test runner for Linux/Mac

echo "========================================"
echo "Fuel Route Optimization API - Tests"
echo "========================================"
echo ""

# Check if Django server is running
echo "Checking if Django server is running..."
if ! curl -s http://localhost:8000/api/route/?start=40.7128,-74.0060\&finish=40.7589,-73.9851 > /dev/null 2>&1; then
    echo "ERROR: Django server is not running!"
    echo "Please start it with: python manage.py runserver"
    exit 1
fi

echo "Django server is running."
echo ""

# Run comprehensive tests
echo "Running comprehensive API tests..."
python test_api_comprehensive.py

echo ""
echo "========================================"
echo "Tests completed!"
echo "========================================"

