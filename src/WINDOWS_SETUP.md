# Windows Setup Guide - Market Indicators Dashboard

## 🪟 Quick Start for Windows Users

### Step 1: Install Python Dependencies

Open **PowerShell** or **Command Prompt** (NOT Cygwin) and run:

```powershell
# Navigate to your project folder
cd "C:\backup_synced\home\dev\projects\GenAI\Market Sentinel"

# Install required packages
pip install pandas requests yfinance numpy
```

If you get permission errors, try:
```powershell
pip install --user pandas requests yfinance numpy
```

### Step 2: Get Your FREE FRED API Key

1. Visit: https://fred.stlouisfed.org/
2. Click "My Account" → "Register" (free account)
3. After login, go to: https://fred.stlouisfed.org/docs/api/api_key.html
4. Click "Request API Key"
5. Copy your API key (looks like: `abc123def456...`)

### Step 3: Configure the Fetcher

1. Open `fetch_indicators.py` in Notepad or your editor
2. Find this line near the bottom (around line 560):
   ```python
   fetcher = MarketIndicatorsFetcher()
   ```
3. Replace it with (paste your actual API key):
   ```python
   fetcher = MarketIndicatorsFetcher(fred_api_key='YOUR_API_KEY_HERE')
   ```
4. Save the file

### Step 4: Fetch Real Market Data

In PowerShell or Command Prompt:

```powershell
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
...
Data saved to market_indicators.json
```

### Step 5: Verify the JSON File

Run the test script:

```powershell
python test_json.py
```

You should see:
```
✅ File exists: market_indicators.json
✅ Valid JSON format
✅ TEST PASSED
```

### Step 6: Open the Dashboard

**Option A: Double-click**
- Just double-click `dashboard.html` in File Explorer
- It will open in your default browser

**Option B: From PowerShell**
```powershell
start dashboard.html
```

**Option C: Specific browser**
```powershell
# Chrome
start chrome dashboard.html

# Firefox
start firefox dashboard.html

# Edge
start msedge dashboard.html
```

### Step 7: Verify It's Working

Look for the indicator in the top-right corner:
- 🟢 **Real Data** = Success! Using market_indicators.json
- ⚠️ **Sample Data** = File not found, using mock data

---

## 🔧 Troubleshooting

### Problem: "No module named 'pandas'"

**Solution:**
```powershell
# Make sure you're using PowerShell or CMD, not Cygwin
python --version
pip --version

# Reinstall
pip install pandas requests yfinance numpy
```

### Problem: HTML shows "⚠️ Sample Data"

**Checklist:**
1. Did `fetch_indicators.py` run successfully?
   ```powershell
   python fetch_indicators.py
   ```

2. Does `market_indicators.json` exist in the same folder as `dashboard.html`?
   ```powershell
   dir market_indicators.json
   ```

3. Test the JSON file:
   ```powershell
   python test_json.py
   ```

4. Try opening dashboard.html from the same folder:
   ```powershell
   cd "C:\backup_synced\home\dev\projects\GenAI\Market Sentinel"
   start dashboard.html
   ```

### Problem: Browser CORS Error

If you see errors like "CORS policy" or "Failed to fetch" in browser console:

**Solution - Use a local web server:**

```powershell
# Option 1: Python built-in server
python -m http.server 8000

# Then open: http://localhost:8000/dashboard.html
```

```powershell
# Option 2: If you have Node.js
npx http-server

# Then open: http://localhost:8080/dashboard.html
```

### Problem: Multiple Python Versions

Check which Python you're using:

```powershell
where python
python --version
```

If you have multiple versions, use the full path:
```powershell
C:\Python312\python.exe -m pip install pandas requests yfinance numpy
C:\Python312\python.exe fetch_indicators.py
```

### Problem: Can't Find pip

Install pip:
```powershell
python -m ensurepip --upgrade
```

---

## 📅 Automate Updates (Windows Task Scheduler)

### Create Scheduled Task

1. Open **Task Scheduler** (search in Start menu)

2. Click "Create Basic Task"

3. **Name:** "Market Indicators Update"

4. **Trigger:** Daily

5. **Recur every:** 1 day

6. **Start time:** Pick a time (e.g., 9:00 AM)

7. **Action:** Start a program

8. **Program/script:**
   ```
   C:\Python312\python.exe
   ```
   (Adjust to your Python path - use `where python` to find it)

9. **Add arguments:**
   ```
   fetch_indicators.py
   ```

10. **Start in:**
    ```
    C:\backup_synced\home\dev\projects\GenAI\Market Sentinel
    ```
    (Your actual folder path)

11. **Advanced settings:**
    - Check "Repeat task every: 6 hours"
    - For a duration of: 1 day

12. Click "Finish"

### Test the Scheduled Task

Right-click the task → "Run"
Check if `market_indicators.json` gets updated.

---

## 🌐 Using a Web Server (Recommended)

For best results, serve the dashboard via HTTP:

### Method 1: Python HTTP Server

```powershell
cd "C:\backup_synced\home\dev\projects\GenAI\Market Sentinel"
python -m http.server 8000
```

Open: http://localhost:8000/dashboard.html

Press `Ctrl+C` to stop the server.

### Method 2: Live Server (VS Code)

1. Install VS Code
2. Install "Live Server" extension
3. Right-click `dashboard.html` → "Open with Live Server"

### Method 3: Node.js http-server

```powershell
npm install -g http-server
http-server
```

Open: http://localhost:8080/dashboard.html

---

## 🎯 File Structure

Make sure all files are in the same folder:

```
C:\backup_synced\home\dev\projects\GenAI\Market Sentinel\
├── dashboard.html              ← Open this in browser
├── fetch_indicators.py         ← Run this to get data
├── market_indicators.json      ← Created after running fetcher
├── test_json.py               ← Test script
├── requirements.txt           ← Dependencies list
├── README.md                  ← Full documentation
└── QUICKSTART.md              ← Quick start guide
```

---

## ✅ Verification Checklist

- [ ] Python 3.8+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] FRED API key obtained (free from fred.stlouisfed.org)
- [ ] API key added to `fetch_indicators.py`
- [ ] Ran `python fetch_indicators.py` successfully
- [ ] `market_indicators.json` file exists
- [ ] Ran `python test_json.py` - shows ✅ TEST PASSED
- [ ] Opened `dashboard.html` in browser
- [ ] Dashboard shows "🟢 Real Data" indicator
- [ ] All 4 indicators display current values
- [ ] Charts render properly

---

## 🚀 Next Steps

Once you have real data loading:

1. **Bookmark the dashboard** - Quick access from browser
2. **Set up automation** - Task Scheduler for auto-updates
3. **Monitor regularly** - Check weekly for market conditions
4. **Customize** - Adjust thresholds in `fetch_indicators.py`

---

## 📞 Getting Help

If you're still stuck:

1. **Check Python version:**
   ```powershell
   python --version
   ```
   Must be 3.8 or higher

2. **Check file locations:**
   ```powershell
   dir
   ```
   All files should be in same folder

3. **Check browser console:**
   - Press F12 in browser
   - Look for error messages
   - Share errors if asking for help

4. **Run test script:**
   ```powershell
   python test_json.py
   ```
   This will diagnose most issues

---

## 💡 Pro Tips for Windows

1. **Use PowerShell ISE** for editing Python files (comes with Windows)

2. **Pin dashboard to taskbar:**
   - Create shortcut to `dashboard.html`
   - Pin shortcut to taskbar

3. **Desktop shortcut for updates:**
   - Create `.bat` file:
     ```batch
     @echo off
     cd "C:\backup_synced\home\dev\projects\GenAI\Market Sentinel"
     python fetch_indicators.py
     pause
     ```
   - Save as `update_data.bat`
   - Double-click to update data

4. **Browser refresh:**
   - Press `Ctrl+F5` for hard refresh
   - Clears cache and reloads data

---

**Happy monitoring! 📈**
