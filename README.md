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

- **Node.js** (v14+) and npm
- **Python** (v3.8+)
- **FRED API Key** (free) - [Get one here](https://fred.stlouisfed.org/docs/api/api_key.html)

### Step 1: Install Python Dependencies

```bash
pip install requests pandas yfinance --break-system-packages
```

### Step 2: Install React Dependencies

```bash
npm install react recharts lucide-react
```

### Step 3: Configure API Access

#### Get FRED API Key (Required for real data)

1. Visit [https://fred.stlouisfed.org/](https://fred.stlouisfed.org/)
2. Create a free account
3. Go to [API Keys page](https://fred.stlouisfed.org/docs/api/api_key.html)
4. Generate a new API key
5. Update `fetch_indicators.py`:

```python
# Replace this line
fetcher = MarketIndicatorsFetcher()

# With this line (add your key)
fetcher = MarketIndicatorsFetcher(fred_api_key='YOUR_API_KEY_HERE')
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
- **Yield Spread**: `T10Y2Y` - 10-Year minus 2-Year Treasury Spread
- **BAA Yield**: `DBAA` - Moody's Seasoned Baa Corporate Bond Yield
- **AAA Yield**: `DAAA` - Moody's Seasoned Aaa Corporate Bond Yield
- **VIX**: `VIXCLS` - CBOE Volatility Index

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

- **Narrow spread** (< 1%): Investors confident
- **Widening spread** (> 2%): Investors demanding risk premium
- **Critical threshold:** > 2.5% indicates stress

**Historical context:**
- 2008 Crisis: Widened to 3.5%
- COVID-19: Spiked to 2.8%
- Normal: 0.8% - 1.5%

### 4. VIX (Volatility Index)

**What it measures:** Expected market volatility (the "fear gauge")

- **Low VIX** (< 15): Complacency, low expected volatility
- **Moderate VIX** (15-25): Normal market conditions
- **High VIX** (> 30): Fear, high expected volatility

**Historical context:**
- 2008 Crisis: Peaked at 80
- COVID-19 Crash: Hit 82.7
- Normal: 12-20

## Probability Model

The dashboard calculates correction probability using a weighted scoring system:

```
Total Score (0-100 points):
├── NFCI Contribution: 0-25 points
│   └── If NFCI > 0: min(25, NFCI × 25)
│
├── Yield Curve: 0-30 points
│   └── If inverted: 20 + min(10, |spread| × 10)
│
├── Credit Spread: 0-25 points
│   └── If spread > 1.5%: min(25, (spread - 1.5) × 25)
│
└── VIX: 0-20 points
    └── If VIX > 20: min(20, (VIX - 20) / 2)

Correction Probability:
├── 3 months:  Score × 0.8
├── 6 months:  Score × 0.95
├── 9 months:  Score × 1.05
└── 12 months: Score × 1.15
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
# market_sentinel
# market_sentinel
