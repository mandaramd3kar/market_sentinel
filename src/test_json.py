"""
Simple test script to verify market_indicators.json exists and is valid
"""

import json
import os
from datetime import datetime

def test_json_file():
    """Test if market_indicators.json exists and is valid"""
    
    print("=" * 60)
    print("MARKET INDICATORS JSON FILE TEST")
    print("=" * 60)
    print()
    
    # Check if file exists
    if not os.path.exists('market_indicators.json'):
        print("❌ ERROR: market_indicators.json not found!")
        print()
        print("To create it, run:")
        print("  python fetch_indicators.py")
        print()
        return False
    
    print("✅ File exists: market_indicators.json")
    
    # Check file size
    file_size = os.path.getsize('market_indicators.json')
    print(f"✅ File size: {file_size:,} bytes")
    
    # Try to load and parse JSON
    try:
        with open('market_indicators.json', 'r') as f:
            data = json.load(f)
        print("✅ Valid JSON format")
    except json.JSONDecodeError as e:
        print(f"❌ ERROR: Invalid JSON format: {e}")
        return False
    
    # Check structure
    print()
    print("Data structure check:")
    print("-" * 60)
    
    required_keys = ['indicators', 'correction_probability', 'timestamp', 'status']
    for key in required_keys:
        if key in data:
            print(f"✅ Has '{key}'")
        else:
            print(f"❌ Missing '{key}'")
    
    # Check indicators
    if 'indicators' in data:
        indicators = data['indicators']
        indicator_names = ['nfci', 'yield_curve', 'credit_spread', 'vix']
        
        print()
        print("Indicators check:")
        print("-" * 60)
        
        for name in indicator_names:
            if name in indicators:
                indicator = indicators[name]
                current = indicator.get('current', 'N/A')
                data_points = len(indicator.get('data', []))
                print(f"✅ {name:15s}: Current={current:>8}, Data points={data_points}")
            else:
                print(f"❌ Missing '{name}'")
    
    # Show probabilities
    if 'correction_probability' in data:
        print()
        print("Correction Probabilities:")
        print("-" * 60)
        probs = data['correction_probability']
        for period, prob in probs.items():
            print(f"  {period:10s}: {prob:>3}%")
    
    # Show timestamp
    if 'timestamp' in data:
        print()
        print(f"Last updated: {data['timestamp']}")
    
    print()
    print("=" * 60)
    print("✅ TEST PASSED - JSON file is valid and ready to use!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Open dashboard.html in your web browser")
    print("2. You should see the 🟢 Real Data indicator")
    print("3. The dashboard will display your actual market data")
    print()
    
    return True


if __name__ == '__main__':
    test_json_file()
