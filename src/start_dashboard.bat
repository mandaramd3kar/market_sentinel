@echo off
echo ============================================================
echo   MARKET INDICATORS DASHBOARD - QUICK LAUNCHER
echo ============================================================
echo.

REM Check if market_indicators.json exists
if not exist "market_indicators.json" (
    echo WARNING: market_indicators.json not found!
    echo.
    echo This means you'll see SAMPLE DATA in the dashboard.
    echo.
    echo To get REAL DATA:
    echo   1. Get a FREE FRED API key from fred.stlouisfed.org
    echo   2. Edit fetch_indicators.py and add your API key
    echo   3. Run: python fetch_indicators.py
    echo.
    pause
)

echo Starting local web server...
echo.
echo The dashboard will open at: http://localhost:8000/dashboard.html
echo.
echo Press Ctrl+C to stop the server when done
echo.
echo ============================================================
echo.

REM Start the server
python -m http.server 8000
