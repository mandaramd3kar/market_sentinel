# QUICK START GUIDE
## Market Correction Indicators Dashboard

### 🚀 Fastest Way to Get Started (3 minutes)

#### Option 1: Test the HTML Dashboard (No Setup Required)

1. **Open the dashboard:**
   ```bash
   # Just open the HTML file in your browser
   open dashboard.html
   # Or on Windows: start dashboard.html
   # Or on Linux: xdg-open dashboard.html
   ```

2. **That's it!** The dashboard will load with sample data immediately.

---

#### Option 2: Get Real Data (5 minutes setup)

**Step 1: Get a FREE FRED API Key**

1. Go to https://fred.stlouisfed.org/
2. Click "My Account" → "Register"
3. After logging in, go to https://fred.stlouisfed.org/docs/api/api_key.html
4. Click "Request API Key"
5. Copy your new API key (looks like: `abc123def456ghi789jkl012mno345pq`)

**Step 2: Install Python Dependencies**

```bash
pip install -r requirements.txt --break-system-packages
```

**Step 3: Configure Your API Key**

Edit `fetch_indicators.py` and replace this line:
```python
fetcher = MarketIndicatorsFetcher()
```

With this line (paste your actual API key):
```python
fetcher = MarketIndicatorsFetcher(fred_api_key='YOUR_API_KEY_HERE')
```

**Step 4: Run the Data Fetcher**

```bash
python fetch_indicators.py
```

You should see:
```
============================================================
FETCHING MARKET CORRECTION INDICATORS
============================================================

Fetching NFCI data...
Fetching Yield Curve data...
Fetching Credit Spread data...
Fetching VIX data from Yahoo Finance...

============================================================
MARKET CORRECTION INDICATORS SUMMARY
============================================================
...
```

**Step 5: View Your Dashboard**

The data is saved to `market_indicators.json`. You can:

1. **Use the HTML dashboard:**
   - Modify `dashboard.html` to load from `market_indicators.json`
   - Or just open it to see sample data

2. **Use the React dashboard:**
   - Import the data into your React app
   - See README.md for full React setup

---

### 📊 Understanding Your Results

**Risk Levels:**
- 🟢 **Low Risk** (<30%): Market conditions appear stable
- 🟡 **Moderate Risk** (30-55%): Some warning signs present
- 🔴 **High Risk** (>55%): Multiple indicators showing stress

**Key Indicators:**
- **NFCI**: Watch for values > 0 (tightening conditions)
- **Yield Curve**: Inverted (negative) = recession warning
- **Credit Spread**: > 2.0% = credit stress
- **VIX**: > 30 = high fear/volatility

---

### 🔄 Automating Updates

**Run every 6 hours (recommended):**

**Linux/Mac:**
```bash
# Edit crontab
crontab -e

# Add this line (replace with your actual path):
0 */6 * * * cd /path/to/dashboard && /usr/bin/python3 fetch_indicators.py
```

**Windows:**
1. Open Task Scheduler
2. Create Basic Task
3. Name: "Market Indicators Update"
4. Trigger: Daily, repeat every 6 hours
5. Action: Start Program → `python.exe`
6. Arguments: `fetch_indicators.py`
7. Start in: Your dashboard directory

---

### 🐛 Troubleshooting

**"Module not found"**
```bash
pip install requests pandas yfinance --break-system-packages
```

**"API key invalid"**
- Double-check you copied the entire key
- Make sure there are no extra spaces
- Verify your FRED account is active

**"No data available"**
- Check your internet connection
- Verify the FRED API is working: https://fred.stlouisfed.org/docs/api/
- Make sure you're not hitting rate limits (120 requests/minute)

**VIX data is stale**
- VIX only updates during market hours (9:30 AM - 4:00 PM ET)
- Wait until market is open for latest data
- Or use paid data provider for real-time quotes

---

### 📈 Next Steps

1. **Customize probability thresholds** - Edit the scoring in `fetch_indicators.py`
2. **Add email alerts** - Get notified when risk levels change
3. **Deploy to cloud** - Run on AWS Lambda, Heroku, or Google Cloud
4. **Add more indicators** - Put/call ratio, margin debt, etc.

---

### 📚 Resources

- **FRED API Docs**: https://fred.stlouisfed.org/docs/api/fred/
- **Full README**: See `README.md` for complete documentation
- **Data Sources**: All indicators use public, free data sources

---

### ⚠️ Important Disclaimer

This tool is for **educational purposes only**. It does NOT constitute financial advice. 

The probability calculations are based on historical patterns and may not predict future market movements. Always:
- Do your own research
- Consult with licensed financial professionals
- Consider your personal risk tolerance
- Never invest based solely on automated indicators

---

### 💡 Pro Tips

1. **Best update frequency**: Every 6 hours (balances freshness vs. API limits)

2. **Watch for trend changes**: A sudden shift in multiple indicators is more significant than absolute values

3. **Combine with other analysis**: Use this alongside fundamental and technical analysis

4. **Historical context matters**: Compare current values to historical crises (2008, 2020)

5. **Don't panic**: Even high probability doesn't mean a correction is certain

---

### 🎯 Example Interpretation

```
Current Values:
NFCI: 0.25 (slightly elevated)
Yield Curve: -0.15% (inverted)
Credit Spread: 1.8% (widening)
VIX: 24 (elevated)

Correction Probability:
3 months: 42%
6 months: 48%

Interpretation:
Moderate risk. Yield curve inversion is concerning, but 
other indicators are not at critical levels. Monitor closely
for further deterioration. Consider defensive positioning
but no need for panic.
```

---

**Need Help?**
- Check the full README.md for detailed documentation
- Review FRED API status if data fetch fails
- Verify your API key at https://fred.stlouisfed.org/

**Built with ❤️ for smart investors**
