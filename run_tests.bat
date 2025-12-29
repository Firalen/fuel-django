@echo off
REM Quick test runner for Windows
echo ========================================
echo Fuel Route Optimization API - Tests
echo ========================================
echo.

REM Check if Django server is running
echo Checking if Django server is running...
curl -s http://localhost:8000/api/route/?start=40.7128,-74.0060^&finish=40.7589,-73.9851 >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Django server is not running!
    echo Please start it with: python manage.py runserver
    pause
    exit /b 1
)

echo Django server is running.
echo.

REM Run comprehensive tests
echo Running comprehensive API tests...
python test_api_comprehensive.py

echo.
echo ========================================
echo Tests completed!
echo ========================================
pause

