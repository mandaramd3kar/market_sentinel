# Market Correction Indicators Dashboard

A professional financial dashboard that tracks four key leading indicators of equity market corrections:

1. **NFCI** - National Financial Conditions Index
2. **Yield Curve** - 10Y-2Y Treasury Spread
3. **Credit Spread** - Corporate BAA-AAA Spread
4. **VIX** - Volatility Index

## Features

✅ **Real-time data** from public sources (FRED, Yahoo Finance)  
✅ **Historical trends** over 3m, 6m, 12m, 2y, and 5y periods  
✅ **Interactive charts** with zoom functionality for 4-year history  
✅ **Correction probability** forecasts for 3m, 6m, 9m, and 12m  
✅ **Professional UI** with financial-grade design  
✅ **Automated data fetching** with Python backend  

## Architecture

```
┌─────────────────────────────────────────────┐
│   React Dashboard (Frontend)                │
│   - Interactive charts                      │
│   - Real-time indicators                    │
│   - Probability forecasts                   │
└──────────────┬──────────────────────────────┘
               │
               │ JSON data
               │
┌──────────────▼──────────────────────────────┐
│   Python Backend (Data Fetcher)             │
│   - FRED API (NFCI, Yields, Credit)        │
│   - Yahoo Finance API (VIX)                │
│   - Trend calculation                       │
│   - Probability modeling                    │
└─────────────────────────────────────────────┘
```

## Installation

### Prerequisites

- **Python** (v3.8+)
- **FRED API Key** (free) - [Get one here](https://fred.stlouisfed.org/docs/api/api_key.html)

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Set Up FRED API Key

**Option 1: Use API Key File (Recommended)**

1. Get your free FRED API key from https://fred.stlouisfed.org/docs/api/api_key.html
2. Create a file named `FRED_API_KEY.txt` in the parent directory (one level up from the project folder)
3. Paste your API key into the file (just the key, nothing else)
4. Save the file

Example:
```
your-project/
├── FRED_API_KEY.txt          ← Create this file here
└── Market Sentinel/
    ├── fetch_indicators.py
    ├── dashboard_v3.html
    └── ...
```

**Option 2: Manual Entry**

If you don't want to use a file, edit `fetch_indicators.py` line ~750 and replace `None` with your API key.

**Note:** The `.gitignore` file is configured to never commit your API key to version control.

### Step 3: Fetch Market Data

```bash
python fetch_indicators.py
```

This will:
- ✅ Automatically load your API key from `../FRED_API_KEY.txt`
- ✅ Fetch real data from FRED and Yahoo Finance
- ✅ Generate `market_indicators.json` with all 6 indicators
- ✅ Display a summary of current market conditions

**Note:** If no API key file is found, the script will use sample data instead.

### Step 4: View the Dashboard

```bash
# Start a local web server
python -m http.server 8000

# Open in your browser
http://localhost:8000/dashboard_v3.html
```

## Usage

### Option 1: Quick Demo (Sample Data)

Run the Python backend with sample data:

```bash
python fetch_indicators.py
```

This generates `market_indicators.json` with sample data.

### Option 2: Real Data (Recommended)

1. **Configure your FRED API key** in `fetch_indicators.py`
2. **Run the data fetcher:**

```bash
python fetch_indicators.py
```

3. **Set up automated updates** (optional):

```bash
# Linux/Mac - Run every 6 hours
crontab -e
# Add this line:
0 */6 * * * /usr/bin/python3 /path/to/fetch_indicators.py

# Windows - Use Task Scheduler
# Create task to run fetch_indicators.py every 6 hours
```

### Option 3: Integrate with React App

```javascript
// In your React app, fetch the data:
fetch('/api/market-indicators')
  .then(res => res.json())
  .then(data => {
    // Use the data in your dashboard
  });
```

## Data Sources

| Indicator | Source | Update Frequency | API |
|-----------|--------|------------------|-----|
| **NFCI** | Chicago Fed | Weekly (Friday) | FRED API |
| **Yield Curve** | U.S. Treasury | Daily | FRED API |
| **Credit Spread** | Moody's | Daily | FRED API |
| **VIX** | CBOE | Real-time* | Yahoo Finance |

*VIX is real-time during market hours (9:30 AM - 4:00 PM ET)

### FRED Series IDs

- **NFCI**: `NFCI` - National Financial Conditions Index
- **10Y Yield**: `DGS10` - 10-Year Treasury Constant Maturity Rate
- **2Y Yield**: `DGS2` - 2-Year Treasury Constant Maturity Rate  
- **Yield Spread**: Calculated as DGS10 - DGS2
- **Credit Spread**: `BAMLC0A4CBBB` - ICE BofA BBB US Corporate Index Option-Adjusted Spread
- **Credit Spread Alt**: `BAMLH0A0HYM2` - ICE BofA High Yield Master II (fallback)
- **VIX**: `^VIX` from Yahoo Finance - CBOE Volatility Index

## Understanding the Indicators

### 1. NFCI (National Financial Conditions Index)

**What it measures:** Overall financial conditions in the U.S.

- **Positive values** = Tighter financial conditions (warning sign)
- **Negative values** = Loose financial conditions (normal)
- **Critical threshold:** > 0.5 indicates significant stress

**Historical context:**
- 2008 Financial Crisis: Peaked at +1.5
- COVID-19 Crash: Spiked to +0.8
- Normal conditions: -0.5 to 0

### 2. Yield Curve (10Y-2Y Spread)

**What it measures:** Difference between long-term and short-term interest rates

- **Positive spread** (normal): Long-term rates > Short-term rates
- **Negative spread** (inverted): Long-term rates < Short-term rates
- **Warning:** Inversion has preceded every recession since 1955

**Historical context:**
- Typical spread: 0.5% to 2.0%
- Inversion warning: < 0%
- Recession typically follows 6-18 months after inversion

### 3. Credit Spread (BAA-AAA)

**What it measures:** Difference between risky and safe corporate bonds

- **Narrow spread** (< 3%): Investors confident
- **Widening spread** (> 5%): Investors demanding risk premium
- **Critical threshold:** > 5% indicates significant stress

**Historical context:**
- 2008 Crisis: Spiked above 6%
- COVID-19: Reached 5-6% range
- Normal: 2-4%

### 4. VIX (Volatility Index)

**What it measures:** Expected market volatility (the "fear gauge")

- **Low VIX** (< 15): Complacency, low expected volatility
- **Moderate VIX** (15-25): Normal market conditions
- **High VIX** (> 30): Fear, high expected volatility

**Historical context:**
- 2008 Crisis: Peaked at 80
- COVID-19 Crash: Hit 82.7
- Normal: 12-20

### 5. S&P 500 Dispersion Index

**What it measures:** How much individual stocks deviate from the index movement

- **High dispersion** (> 90): Stocks moving independently (normal, healthy market)
- **Medium dispersion** (70-90): Some convergence in stock movements
- **Low dispersion** (< 70): Stocks moving together (crisis indicator)

**Why it matters:**
During market crises, correlations between stocks increase dramatically as investors sell indiscriminately. Low dispersion indicates that stock-specific fundamentals matter less and systematic risk dominates.

**Historical context:**
- 2008 Crisis: Dispersion dropped to 60-70 range
- COVID-19: Brief drop to 65-75
- Normal: 85-110
- Bull markets: Often >100

**Data source:** CBOE ^DSPX (S&P 500 Dispersion Index) from Yahoo Finance

### 6. Implied Correlation Index

**What it measures:** The degree to which stocks are expected to move together

- **Low correlation** (< 55): Stocks moving independently (normal)
- **Medium correlation** (55-70): Moderate co-movement
- **High correlation** (> 70): Stocks moving in lockstep (crisis indicator)

**Why it matters:**
Rising correlation means diversification benefits disappear. When all stocks fall together, traditional portfolio diversification fails to protect investors.

**Data source:** CBOE ^COR1M (1-Month Implied Correlation Index) from Yahoo Finance
- COR1M values are expressed as correlation percentages (0-100)
- Higher values indicate stocks are moving more closely together

**Historical context:**
- 2008 Crisis: Spiked above 75
- COVID-19: Reached 70-80
- Normal: 40-55
- Low correlation periods: <40 (ideal for stock picking)

**Crisis pattern:** 
Both dispersion and correlation move inversely during stress:
- Dispersion ↓ + Correlation ↑ = Strong crisis signal
- When combined, these provide early warning of systematic market stress

## Probability Model

The dashboard calculates correction probability using a weighted scoring system:

```
Total Score (0-100 points):
├── NFCI Contribution: 0-25 points
│   └── If NFCI > 0.5: 25 points
│   └── If NFCI > 0: 15 points
│
├── Yield Curve: 0-30 points
│   └── If inverted < -0.5%: 30 points
│   └── If inverted < 0%: 20 points
│
├── Credit Spread: 0-25 points
│   └── If spread > 5%: 25 points
│   └── If spread > 3%: 15 points
│
└── VIX: 0-20 points
    └── If VIX > 30: 20 points
    └── If VIX > 20: 10 points

Correction Probability (always 5-95%):
├── 3 months:  max(5, min(85, Base Score))
├── 6 months:  max(8, min(90, Base × 1.15))
├── 9 months:  max(10, min(92, Base × 1.25))
└── 12 months: max(12, min(95, Base × 1.35))

Baseline Risk (even in perfect market conditions):
├── 3 months:  5% minimum
├── 6 months:  8% minimum
├── 9 months:  10% minimum
└── 12 months: 12% minimum

Note: Markets always have inherent uncertainty, so probability
      never reaches 0% (perfect safety) or 100% (absolute certainty)
```

### Risk Levels

- **Low Risk:** < 30% average probability (Green)
- **Moderate Risk:** 30-55% average probability (Yellow)
- **High Risk:** > 55% average probability (Red)

## API Response Format

```json
{
  "indicators": {
    "nfci": {
      "name": "NFCI",
      "current": -0.15,
      "data": [
        {"date": "2022-01-01", "value": -0.45},
        {"date": "2022-01-08", "value": -0.42}
      ],
      "trend": {
        "3m": {"change": 0.05, "percent_change": 2.3, "direction": "up"},
        "6m": {"change": 0.12, "percent_change": 5.1, "direction": "up"}
      },
      "last_updated": "2024-02-01T10:30:00"
    }
  },
  "correction_probability": {
    "3m": 25,
    "6m": 32,
    "9m": 38,
    "12m": 42
  },
  "status": {
    "level": "moderate",
    "text": "Moderate Risk",
    "color": "#f59e0b"
  },
  "timestamp": "2024-02-01T10:30:00"
}
```

## Customization

### Adjust Probability Thresholds

Edit `fetch_indicators.py`:

```python
def calculate_correction_probability(self, indicators: Dict) -> Dict:
    # Modify weights here
    if nfci > 0:
        base_score += min(25, nfci * 30)  # Increase NFCI weight
    
    # Adjust time decay
    probabilities = {
        '3m': min(95, round(base_score * 0.9)),  # More aggressive
        # ...
    }
```

### Change Update Frequency

Recommended update schedules:

- **High frequency:** Every 1 hour (during market hours)
- **Standard:** Every 6 hours
- **Conservative:** Daily at market close (4:30 PM ET)

### Add Custom Indicators

Add new indicators in `fetch_indicators.py`:

```python
def fetch_custom_indicator(self) -> Dict:
    df = self.fetch_fred_data('YOUR_SERIES_ID')
    return self._process_indicator_data(df, 'Custom Name')
```

## Deployment

### Local Development

```bash
# Terminal 1: Run data fetcher
python fetch_indicators.py

# Terminal 2: Start React app
npm start
```

### Production Deployment

1. **Backend Options:**
   - AWS Lambda (scheduled every 6 hours)
   - Google Cloud Functions
   - Heroku with scheduler
   - Linux server with cron

2. **Frontend Options:**
   - Vercel (recommended for React)
   - Netlify
   - AWS S3 + CloudFront
   - GitHub Pages

3. **Database (optional):**
   - Store historical data in PostgreSQL, MongoDB, or Firestore
   - Enable faster queries and custom analytics

## Limitations & Disclaimers

⚠️ **Important Notes:**

1. **Not Financial Advice:** This tool is for educational purposes only. Always consult financial professionals before making investment decisions.

2. **Data Lag:** 
   - NFCI updates weekly (Friday)
   - Other indicators update daily
   - VIX is near real-time during market hours

3. **Probability Model:** Based on historical patterns. Past performance doesn't guarantee future results.

4. **API Limits:**
   - FRED API: 120 requests/minute
   - Yahoo Finance: Rate limited (use sparingly)

## Troubleshooting

### Issue: "No data available"

**Solution:** 
- Verify FRED API key is correct
- Check internet connection
- Ensure series IDs haven't changed

### Issue: "Module not found"

**Solution:**
```bash
pip install requests pandas yfinance --break-system-packages
```

### Issue: VIX data outdated

**Solution:**
- VIX updates only during market hours
- Use `fetch_vix_yahoo()` for more current data
- Consider paid data feed for real-time quotes

## Contributing

Suggestions for improvement:

1. Add more indicators (put/call ratio, margin debt, etc.)
2. Machine learning for probability modeling
3. Email/SMS alerts when risk levels change
4. Portfolio stress testing
5. Sector-specific indicators

## Resources

- [FRED API Documentation](https://fred.stlouisfed.org/docs/api/fred/)
- [Understanding the Yield Curve](https://www.investopedia.com/terms/y/yieldcurve.asp)
- [NFCI Overview](https://www.chicagofed.org/research/data/nfci/index)
- [VIX White Paper](https://cdn.cboe.com/resources/vix/vixwhite.pdf)

## License

MIT License - Free to use and modify

## Support

For issues or questions:
- Open a GitHub issue
- Check FRED API status: https://fred.stlouisfed.org/docs/api/
- Review API documentation

---

**Built with:** React, Recharts, Python, FRED API, Yahoo Finance API

**Last Updated:** February 2024
