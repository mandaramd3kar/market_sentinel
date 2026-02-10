"""
Comprehensive debugging script for Market Indicators Dashboard
Run this to diagnose why the dashboard shows sample data
"""

import os
import json
import sys
from pathlib import Path

def print_header(text):
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def print_section(text):
    print("\n" + "-" * 70)
    print(f"  {text}")
    print("-" * 70)

def check_python_environment():
    print_header("PYTHON ENVIRONMENT CHECK")
    
    print(f"Python version: {sys.version}")
    print(f"Python executable: {sys.executable}")
    print(f"Current directory: {os.getcwd()}")
    
    # Check for required modules
    print_section("Required Modules")
    modules = ['pandas', 'requests', 'yfinance', 'numpy']
    all_installed = True
    
    for module in modules:
        try:
            __import__(module)
            print(f"  ✅ {module:15s} - Installed")
        except ImportError:
            print(f"  ❌ {module:15s} - NOT INSTALLED")
            all_installed = False
    
    if not all_installed:
        print("\n⚠️  Install missing modules with:")
        print("  pip install pandas requests yfinance numpy")
        return False
    
    return True

def check_files():
    print_header("FILE STRUCTURE CHECK")
    
    required_files = [
        'fetch_indicators.py',
        'dashboard.html',
        'test_json.py'
    ]
    
    optional_files = [
        'market_indicators.json',
        'requirements.txt',
        'README.md'
    ]
    
    print_section("Required Files")
    all_present = True
    for filename in required_files:
        if os.path.exists(filename):
            size = os.path.getsize(filename)
            print(f"  ✅ {filename:30s} ({size:,} bytes)")
        else:
            print(f"  ❌ {filename:30s} - NOT FOUND")
            all_present = False
    
    print_section("Optional Files")
    for filename in optional_files:
        if os.path.exists(filename):
            size = os.path.getsize(filename)
            print(f"  ✅ {filename:30s} ({size:,} bytes)")
        else:
            print(f"  ⚠️  {filename:30s} - Not found (will be created)")
    
    return all_present

def check_json_file():
    print_header("JSON FILE CHECK")
    
    if not os.path.exists('market_indicators.json'):
        print("❌ market_indicators.json NOT FOUND")
        print("\nThis is why you're seeing sample data!")
        print("\nTo fix:")
        print("  1. Make sure you have a FRED API key")
        print("  2. Edit fetch_indicators.py and add your API key")
        print("  3. Run: python fetch_indicators.py")
        return False
    
    print(f"✅ File exists: market_indicators.json")
    
    # Check file size
    file_size = os.path.getsize('market_indicators.json')
    print(f"   File size: {file_size:,} bytes")
    
    if file_size < 100:
        print("   ⚠️  WARNING: File seems too small!")
        return False
    
    # Check if valid JSON
    try:
        with open('market_indicators.json', 'r') as f:
            data = json.load(f)
        print("   ✅ Valid JSON format")
    except json.JSONDecodeError as e:
        print(f"   ❌ Invalid JSON: {e}")
        return False
    
    # Check structure
    print_section("JSON Structure")
    
    required_keys = ['indicators', 'correction_probability', 'timestamp', 'status']
    for key in required_keys:
        if key in data:
            print(f"  ✅ Has '{key}'")
        else:
            print(f"  ❌ Missing '{key}'")
            return False
    
    # Show sample of actual data
    print_section("Current Data Preview")
    
    if 'indicators' in data:
        for name, indicator in data['indicators'].items():
            current = indicator.get('current', 'N/A')
            print(f"  {name:15s}: {current}")
    
    if 'correction_probability' in data:
        print("\n  Correction Probability:")
        for period, prob in data['correction_probability'].items():
            print(f"    {period}: {prob}%")
    
    if 'timestamp' in data:
        print(f"\n  Last updated: {data['timestamp']}")
    
    return True

def check_dashboard_html():
    print_header("DASHBOARD.HTML CHECK")
    
    if not os.path.exists('dashboard.html'):
        print("❌ dashboard.html NOT FOUND")
        return False
    
    print("✅ dashboard.html exists")
    
    # Read the HTML file
    with open('dashboard.html', 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    # Check if it has the updated code to load JSON
    if "fetch('market_indicators.json')" in html_content:
        print("✅ HTML has code to load market_indicators.json")
    else:
        print("❌ HTML is outdated - doesn't load market_indicators.json")
        print("\n⚠️  You need the updated dashboard.html file!")
        return False
    
    if "dataSourceIndicator" in html_content:
        print("✅ HTML has data source indicator")
    else:
        print("⚠️  HTML might be an older version")
    
    return True

def check_browser_compatibility():
    print_header("BROWSER COMPATIBILITY")
    
    print("To view the dashboard properly:")
    print("  1. Open dashboard.html in a modern browser")
    print("  2. Make sure both files are in the SAME folder:")
    print("     - dashboard.html")
    print("     - market_indicators.json")
    print("  3. If using Chrome/Edge, you may need to run a local server")
    print()
    print("🔥 IMPORTANT: Browser CORS Policy")
    print("   Some browsers block file:// protocol from loading JSON files")
    print()
    print("✅ SOLUTION: Use a local web server")
    print("   Run this command in the same folder:")
    print("   python -m http.server 8000")
    print()
    print("   Then open: http://localhost:8000/dashboard.html")

def provide_solutions():
    print_header("STEP-BY-STEP SOLUTION")
    
    print("\n📋 Follow these steps IN ORDER:")
    print()
    print("STEP 1: Verify you're in the right folder")
    print(f"  Current folder: {os.getcwd()}")
    print("  Run: dir (to see files)")
    print()
    
    print("STEP 2: Install Python packages (if not already done)")
    print("  pip install pandas requests yfinance numpy")
    print()
    
    print("STEP 3: Get FRED API key (if you don't have one)")
    print("  Visit: https://fred.stlouisfed.org/docs/api/api_key.html")
    print()
    
    print("STEP 4: Edit fetch_indicators.py")
    print("  Find line ~560:")
    print("    fetcher = MarketIndicatorsFetcher()")
    print("  Change to:")
    print("    fetcher = MarketIndicatorsFetcher(fred_api_key='YOUR_KEY_HERE')")
    print()
    
    print("STEP 5: Run the fetcher")
    print("  python fetch_indicators.py")
    print("  This creates market_indicators.json")
    print()
    
    print("STEP 6: Verify the JSON file")
    print("  python test_json.py")
    print("  Should show: ✅ TEST PASSED")
    print()
    
    print("STEP 7: Start a local web server (IMPORTANT!)")
    print("  python -m http.server 8000")
    print()
    
    print("STEP 8: Open in browser")
    print("  Navigate to: http://localhost:8000/dashboard.html")
    print("  You should see: 🟢 Real Data")
    print()

def main():
    print("\n" + "=" * 70)
    print("  MARKET INDICATORS DASHBOARD - DIAGNOSTIC TOOL")
    print("=" * 70)
    print(f"\nRunning diagnostics in: {os.getcwd()}\n")
    
    # Run all checks
    env_ok = check_python_environment()
    files_ok = check_files()
    json_ok = check_json_file()
    html_ok = check_dashboard_html()
    
    # Summary
    print_header("DIAGNOSTIC SUMMARY")
    
    issues = []
    
    if not env_ok:
        issues.append("❌ Python environment issues (missing packages)")
    else:
        print("✅ Python environment OK")
    
    if not files_ok:
        issues.append("❌ Missing required files")
    else:
        print("✅ All required files present")
    
    if not json_ok:
        issues.append("❌ market_indicators.json missing or invalid")
    else:
        print("✅ market_indicators.json is valid")
    
    if not html_ok:
        issues.append("❌ dashboard.html issues")
    else:
        print("✅ dashboard.html is updated")
    
    # Print issues and solutions
    if issues:
        print("\n🔥 ISSUES FOUND:")
        for issue in issues:
            print(f"  {issue}")
        
        check_browser_compatibility()
        provide_solutions()
    else:
        print("\n🎉 ALL CHECKS PASSED!")
        print("\n✅ Everything looks good on the file system side.")
        print("\n🔍 If you're STILL seeing sample data:")
        print()
        check_browser_compatibility()
        print()
        print("📝 Additional checks:")
        print("  1. Hard refresh browser: Ctrl+F5 (Windows) or Cmd+Shift+R (Mac)")
        print("  2. Clear browser cache")
        print("  3. Open browser developer tools (F12) and check Console for errors")
        print("  4. Make sure you're opening: http://localhost:8000/dashboard.html")
        print("     NOT: file:///C:/path/to/dashboard.html")
    
    print("\n" + "=" * 70)
    print()

if __name__ == '__main__':
    main()
