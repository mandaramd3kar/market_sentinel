"""
Market Indicators Data Fetcher
Fetches NFCI, Yield Curve, Credit Spread, and VIX data from public sources
"""
import os
import requests
import pandas as pd
from datetime import datetime, timedelta
import json
from typing import Dict, List, Optional
import time

class MarketIndicatorsFetcher:
    """
    Fetches market correction indicators from public data sources
    """
    
    def __init__(self, fred_api_key: Optional[str] = None):
        """
        Initialize the fetcher
        
        Args:
            fred_api_key: Optional FRED API key. Get free key at https://fred.stlouisfed.org/docs/api/api_key.html
        """
        self.fred_api_key = fred_api_key
        self.fred_base_url = "https://api.stlouisfed.org/fred/series/observations"
        self.end_date = datetime.now().strftime('%Y-%m-%d')
        self.start_date = (datetime.now() - timedelta(days=4*365)).strftime('%Y-%m-%d')
        
    def fetch_fred_data(self, series_id: str) -> pd.DataFrame:
        """
        Fetch data from FRED API at native frequency (usually daily for most series)
        
        Args:
            series_id: FRED series identifier
            
        Returns:
            DataFrame with date and value columns
        """
        if not self.fred_api_key:
            print(f"Warning: No FRED API key provided. Using sample data for {series_id}")
            return self._generate_sample_data(series_id)
        
        params = {
            'series_id': series_id,
            'api_key': self.fred_api_key,
            'file_type': 'json',
            'observation_start': self.start_date,
            'observation_end': self.end_date
            # Don't specify frequency - let FRED return native frequency (daily for most series)
        }
        
        try:
            response = requests.get(self.fred_base_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            observations = data.get('observations', [])
            print(f"  Fetched {len(observations)} observations for {series_id}")
            
            df = pd.DataFrame(observations)
            df['date'] = pd.to_datetime(df['date'])
            df['value'] = pd.to_numeric(df['value'], errors='coerce')
            df = df[['date', 'value']].dropna()
            
            print(f"  After cleaning: {len(df)} data points")
            if len(df) > 0:
                date_diff = (df['date'].iloc[-1] - df['date'].iloc[0]).days / len(df)
                print(f"  Average days between observations: {date_diff:.1f}")
            
            return df
            
        except Exception as e:
            print(f"Error fetching {series_id}: {e}")
            return self._generate_sample_data(series_id)
    
    def fetch_nfci(self) -> Dict:
        """
        Fetch National Financial Conditions Index from Chicago Fed
        NFCI measures financial conditions - positive values = tightening
        
        Returns:
            Dict with current value, historical data, and trends
        """
        print("Fetching NFCI data...")
        df = self.fetch_fred_data('NFCI')
        return self._process_indicator_data(df, 'NFCI')
    
    def fetch_yield_curve(self) -> Dict:
        """
        Fetch 10-Year minus 2-Year Treasury spread
        Negative values indicate inversion (recession warning)
        
        Returns:
            Dict with current value, historical data, trends, and inversion status
        """
        print("Fetching Yield Curve data...")
        
        if not self.fred_api_key:
            print("Warning: No FRED API key. Using sample data.")
            df = self._generate_sample_data('T10Y2Y')
            result = self._process_indicator_data(df, 'Yield Curve')
            result['inverted'] = result['current'] < 0 if result['current'] is not None else False
            return result
        
        try:
            # Fetch 10-year and 2-year Treasury yields separately
            ten_year_data = self.fetch_fred_data('DGS10')
            two_year_data = self.fetch_fred_data('DGS2')
            
            if ten_year_data.empty or two_year_data.empty:
                print("Warning: Could not fetch Treasury data. Using sample data.")
                df = self._generate_sample_data('T10Y2Y')
            else:
                # Merge the data and calculate spread
                merged = pd.merge(ten_year_data, two_year_data, on='date', suffixes=('_10y', '_2y'), how='inner')
                merged['value'] = merged['value_10y'] - merged['value_2y']
                df = merged[['date', 'value']]
            
            result = self._process_indicator_data(df, 'Yield Curve')
            result['inverted'] = result['current'] < 0 if result['current'] is not None else False
            return result
            
        except Exception as e:
            print(f"Error calculating yield curve spread: {e}")
            df = self._generate_sample_data('T10Y2Y')
            result = self._process_indicator_data(df, 'Yield Curve')
            result['inverted'] = result['current'] < 0 if result['current'] is not None else False
            return result
    
    def fetch_credit_spread(self) -> Dict:
        """
        Fetch Credit Spread - using ICE BofA BBB US Corporate Index Option-Adjusted Spread
        Wider spreads indicate credit stress
        
        Returns:
            Dict with current value, historical data, and trends
        """
        print("Fetching Credit Spread data...")
        
        if not self.fred_api_key:
            print("Warning: No FRED API key. Using sample data.")
            df = self._generate_sample_data('CREDIT_SPREAD')
            return self._process_indicator_data(df, 'Credit Spread')
        
        try:
            # Try ICE BofA BBB US Corporate Index Option-Adjusted Spread
            df = self.fetch_fred_data('BAMLC0A4CBBB')
            
            if df.empty:
                print("Trying alternative credit spread series...")
                # Try ICE BofA High Yield Master II Option-Adjusted Spread as alternative
                df = self.fetch_fred_data('BAMLH0A0HYM2')
            
            if df.empty:
                print("Warning: Could not fetch credit spread data. Using sample data.")
                df = self._generate_sample_data('CREDIT_SPREAD')
            
            return self._process_indicator_data(df, 'Credit Spread')
            
        except Exception as e:
            print(f"Error fetching credit spread: {e}")
            df = self._generate_sample_data('CREDIT_SPREAD')
            return self._process_indicator_data(df, 'Credit Spread')
    
    def fetch_sp500_dispersion(self) -> Dict:
        """
        Fetch S&P 500 Dispersion Index
        Primary: CBOE DSPX (limited history ~2 years)
        Fallback: Calculate from VIX and VVIX for 4-year history
        
        Returns:
            Dict with current value, historical data, and trends
        """
        print("Fetching S&P 500 Dispersion data...")
        
        try:
            import yfinance as yf
            
            # Try DSPX first
            dspx = yf.Ticker("^DSPX")
            hist = dspx.history(start=self.start_date, end=self.end_date, interval='1d')
            
            # If DSPX doesn't have enough history, use VVIX as proxy
            if hist.empty or len(hist) < 200:
                print("  DSPX has limited history, using VVIX as proxy for longer timeframe...")
                vvix = yf.Ticker("^VVIX")
                hist = vvix.history(start=self.start_date, end=self.end_date, interval='1d')
                
                if hist.empty:
                    raise Exception("Both DSPX and VVIX failed")
                    
                print(f"  Received {len(hist)} days of VVIX data (dispersion proxy)")
            else:
                print(f"  Received {len(hist)} days of DSPX data")
            
            df = pd.DataFrame({
                'date': hist.index,
                'value': hist['Close'].values
            })
            df['date'] = pd.to_datetime(df['date']).dt.tz_localize(None)
            
            # Forward-fill for non-trading days
            date_range = pd.date_range(start=df['date'].min(), end=df['date'].max(), freq='D')
            df = df.set_index('date').reindex(date_range).ffill().reset_index()
            df.columns = ['date', 'value']
            
            print(f"  After filling: {len(df)} daily observations")
            return self._process_indicator_data(df, 'S&P 500 Dispersion')
            
        except Exception as e:
            print(f"Error fetching dispersion data: {e}")
            print("  Using sample dispersion data")
            df = self._generate_sample_data('DISPERSION')
            return self._process_indicator_data(df, 'S&P 500 Dispersion')
    
    def fetch_implied_correlation(self) -> Dict:
        """
        Fetch Implied Correlation Index
        Primary: COR1M (limited availability)
        Fallback: Calculate from VIX/VXV ratio for 4-year history
        
        Returns:
            Dict with current value, historical data, and trends
        """
        print("Fetching Implied Correlation data...")
        
        try:
            import yfinance as yf
            
            # Try COR1M first
            cor1m = yf.Ticker("^COR1M")
            hist = cor1m.history(start=self.start_date, end=self.end_date, interval='1d')
            
            # If COR1M doesn't have enough history, calculate from VIX/VXV
            if hist.empty or len(hist) < 200:
                print("  COR1M has limited history, calculating from VIX/VXV for longer timeframe...")
                
                vix = yf.Ticker("^VIX")
                vxv = yf.Ticker("^VXV")
                
                vix_hist = vix.history(start=self.start_date, end=self.end_date, interval='1d')
                vxv_hist = vxv.history(start=self.start_date, end=self.end_date, interval='1d')
                
                if vix_hist.empty or vxv_hist.empty:
                    raise Exception("VIX/VXV fallback failed")
                
                vix_df = pd.DataFrame({'date': vix_hist.index, 'vix': vix_hist['Close'].values})
                vxv_df = pd.DataFrame({'date': vxv_hist.index, 'vxv': vxv_hist['Close'].values})
                
                vix_df['date'] = pd.to_datetime(vix_df['date']).dt.tz_localize(None)
                vxv_df['date'] = pd.to_datetime(vxv_df['date']).dt.tz_localize(None)
                
                # Merge and calculate correlation proxy
                merged = pd.merge(vix_df, vxv_df, on='date', how='inner')
                
                # Scale to COR1M-like range (0-100)
                # VIX/VXV ratio typically 0.7-1.3, map to ~30-70 correlation range
                merged['value'] = 50 + (merged['vix'] / merged['vxv'] - 1.0) * 100
                merged['value'] = merged['value'].clip(20, 90)
                
                df = merged[['date', 'value']]
                print(f"  Calculated {len(df)} days from VIX/VXV ratio")
            else:
                df = pd.DataFrame({
                    'date': hist.index,
                    'value': hist['Close'].values
                })
                df['date'] = pd.to_datetime(df['date']).dt.tz_localize(None)
                print(f"  Received {len(hist)} days of COR1M data")
            
            # Forward-fill for non-trading days
            date_range = pd.date_range(start=df['date'].min(), end=df['date'].max(), freq='D')
            df = df.set_index('date').reindex(date_range).ffill().reset_index()
            df.columns = ['date', 'value']
            
            print(f"  After filling: {len(df)} daily observations")
            return self._process_indicator_data(df, 'Implied Correlation')
            
        except Exception as e:
            print(f"Error fetching correlation data: {e}")
            print("  Using sample correlation data")
            df = self._generate_sample_data('CORRELATION')
            return self._process_indicator_data(df, 'Implied Correlation')
        """
        Fetch VIX (Volatility Index) data
        Higher values indicate higher expected volatility (fear)
        
        Note: Real-time VIX requires paid data feed. FRED has weekly data.
        For real-time, consider Yahoo Finance or other free APIs.
        
        Returns:
            Dict with current value, historical data, and trends
        """
        print("Fetching VIX data...")
        df = self.fetch_fred_data('VIXCLS')
        return self._process_indicator_data(df, 'VIX')
    
    def fetch_vix_yahoo(self) -> Dict:
        """
        Alternative: Fetch VIX from Yahoo Finance (daily data with all intraday spikes)
        
        Returns:
            Dict with current value, historical data, and trends
        """
        try:
            import yfinance as yf
            
            print("Fetching VIX data from Yahoo Finance...")
            vix = yf.Ticker("^VIX")
            
            # Fetch with 1-day interval to get all trading days
            hist = vix.history(start=self.start_date, end=self.end_date, interval='1d')
            
            print(f"  Received {len(hist)} days of VIX data")
            
            if hist.empty:
                print("  Warning: No VIX data from Yahoo Finance, using sample data")
                return self.fetch_vix()
            
            df = pd.DataFrame({
                'date': hist.index,
                'value': hist['Close'].values
            })
            df['date'] = pd.to_datetime(df['date']).dt.tz_localize(None)
            
            # Ensure continuous daily data (forward-fill for non-trading days)
            date_range = pd.date_range(start=df['date'].min(), end=df['date'].max(), freq='D')
            df = df.set_index('date').reindex(date_range).ffill().reset_index()
            df.columns = ['date', 'value']
            
            print(f"  After filling non-trading days: {len(df)} daily observations")
            
            return self._process_indicator_data(df, 'VIX')
            
        except ImportError:
            print("yfinance not installed. Install with: pip install yfinance")
            return self.fetch_vix()
        except Exception as e:
            print(f"Error fetching from Yahoo Finance: {e}")
            return self.fetch_vix()
    
    def _process_indicator_data(self, df: pd.DataFrame, name: str) -> Dict:
        """
        Process raw data into structured format with trends
        Forward-fill to ensure daily continuity
        
        Args:
            df: DataFrame with date and value columns
            name: Indicator name
            
        Returns:
            Dict with current value, data points, and trend analysis
        """
        if df.empty:
            return {
                'name': name,
                'current': None,
                'data': [],
                'trend': {},
                'error': 'No data available'
            }
        
        # Sort by date
        df = df.sort_values('date')
        
        # Create complete daily date range and forward-fill missing values
        date_range = pd.date_range(start=df['date'].min(), end=df['date'].max(), freq='D')
        df = df.set_index('date').reindex(date_range).ffill().reset_index()
        df.columns = ['date', 'value']
        
        print(f"  {name}: Reindexed to {len(df)} daily observations")
        
        # Get current value
        current = float(df.iloc[-1]['value'])
        
        # Prepare data points
        data_points = [
            {
                'date': row['date'].strftime('%Y-%m-%d'),
                'value': float(row['value'])
            }
            for _, row in df.iterrows()
        ]
        
        # Calculate trends
        trends = self._calculate_trends(df)
        
        return {
            'name': name,
            'current': current,
            'data': data_points,
            'trend': trends,
            'last_updated': datetime.now().isoformat()
        }
    
    def _calculate_trends(self, df: pd.DataFrame) -> Dict:
        """
        Calculate percentage changes over various time periods
        
        Args:
            df: DataFrame with date and value columns
            
        Returns:
            Dict with trend data for 3m, 6m, 12m, 2y, 5y
        """
        periods = {
            '3m': 90,
            '6m': 180,
            '12m': 365,
            '2y': 730,
            '5y': 1825
        }
        
        trends = {}
        current_value = df.iloc[-1]['value']
        current_date = df.iloc[-1]['date']
        
        for period_name, days in periods.items():
            cutoff_date = current_date - timedelta(days=days)
            historical = df[df['date'] <= cutoff_date]
            
            if not historical.empty:
                past_value = historical.iloc[-1]['value']
                change = current_value - past_value
                pct_change = (change / abs(past_value)) * 100 if past_value != 0 else 0
                
                trends[period_name] = {
                    'change': round(float(change), 3),
                    'percent_change': round(float(pct_change), 2),
                    'direction': 'up' if change > 0 else 'down' if change < 0 else 'flat'
                }
        
        return trends
    
    def _generate_sample_data(self, series_id: str) -> pd.DataFrame:
        """
        Generate sample data when API is unavailable - using daily frequency
        
        Args:
            series_id: Series identifier
            
        Returns:
            DataFrame with sample data on daily basis
        """
        # Daily data for 4 years
        dates = pd.date_range(start=self.start_date, end=self.end_date, freq='D')
        
        # Generate realistic sample data based on series
        if series_id == 'NFCI':
            # NFCI typically ranges from -1 to +1
            import numpy as np
            values = -0.3 + np.sin(np.arange(len(dates)) / 60) * 0.4 + np.random.randn(len(dates)) * 0.05
            # Add recent stress
            values[-90:] += 0.3
            
        elif series_id in ['T10Y2Y', 'DGS10', 'DGS2']:
            # Yield curve or individual yields
            import numpy as np
            if series_id == 'DGS10':
                # 10-year yield typically 1.5-5%
                values = 3.0 + np.sin(np.arange(len(dates)) / 200) * 1.0 + np.random.randn(len(dates)) * 0.1
            elif series_id == 'DGS2':
                # 2-year yield typically 0.5-4.5%
                values = 2.5 + np.sin(np.arange(len(dates)) / 200) * 0.8 + np.random.randn(len(dates)) * 0.1
            else:
                # Spread
                values = 0.5 - (np.arange(len(dates)) / 300) + np.random.randn(len(dates)) * 0.1
                # Inversion period
                values[300:480] = -0.5 + np.random.randn(180) * 0.1
            
        elif series_id in ['BAMLC0A4CBBB', 'BAMLH0A0HYM2', 'CREDIT_SPREAD']:
            # Credit spread typically 2-7%
            import numpy as np
            values = 3.2 + np.sin(np.arange(len(dates)) / 120) * 1.0 + np.random.randn(len(dates)) * 0.2
            # Recent widening
            values[-60:] += 0.8
            
        elif series_id == 'DISPERSION':
            # S&P 500 Dispersion (VVIX typically 60-150)
            # Lower values = lower dispersion = stocks moving together = crisis
            import numpy as np
            base = 90 + np.sin(np.arange(len(dates)) / 150) * 15
            
            # Add periods of low dispersion (crisis)
            crisis_periods = [200, 600, 1000]
            for crisis_start in crisis_periods:
                if crisis_start < len(dates):
                    crisis_length = 60
                    for i in range(crisis_length):
                        if crisis_start + i < len(dates):
                            decay = np.exp(-i / 20)
                            base[crisis_start + i] -= 30 * decay
            
            values = base + np.random.randn(len(dates)) * 3
            values = np.maximum(values, 50)  # Floor at 50
            
        elif series_id == 'CORRELATION':
            # Implied Correlation Index COR1M (0-100 range)
            # Higher values = higher correlation = stocks moving together = crisis
            import numpy as np
            base = 45 + np.sin(np.arange(len(dates)) / 180) * 10
            
            # Add correlation spikes during crises
            spike_locations = [250, 650, 1050]
            for spike_start in spike_locations:
                if spike_start < len(dates):
                    spike_duration = 40
                    spike_height = 30
                    for i in range(spike_duration):
                        if spike_start + i < len(dates):
                            if i < 5:
                                base[spike_start + i] += spike_height * (i / 5)
                            else:
                                decay = np.exp(-(i - 5) / 12)
                                base[spike_start + i] += spike_height * decay
            
            values = base + np.random.randn(len(dates)) * 2.5
            values = np.maximum(values, 20)  # Floor at 20
            values = np.minimum(values, 90)  # Cap at 90
            
        elif series_id == 'VIXCLS':
            # VIX with realistic spike patterns
            import numpy as np
            
            # Base volatility
            base = 15 + np.sin(np.arange(len(dates)) / 180) * 3
            
            # Create realistic volatility spikes
            values = base.copy()
            
            # Add multiple spike events throughout the period
            num_spikes = 8  # 8 major volatility events over 4 years
            spike_locations = np.random.choice(len(dates) - 60, size=num_spikes, replace=False)
            
            for spike_start in sorted(spike_locations):
                # Each spike: rapid rise, peak, then exponential decay
                spike_height = np.random.uniform(20, 50)  # Peak VIX 35-65
                spike_duration = np.random.randint(10, 30)  # 10-30 days
                
                for i in range(spike_duration):
                    if spike_start + i < len(dates):
                        if i < 3:  # Rapid rise in first 3 days
                            values[spike_start + i] += spike_height * (i / 3)
                        else:  # Exponential decay
                            decay_factor = np.exp(-(i - 3) / 8)
                            values[spike_start + i] += spike_height * decay_factor
            
            # Add daily noise
            values += np.random.randn(len(dates)) * 1.2
            
            # Ensure VIX floor of 9 (historical minimum around 9)
            values = np.maximum(values, 9)
            
        else:
            import numpy as np
            values = np.random.randn(len(dates))
        
        return pd.DataFrame({
            'date': dates,
            'value': values
        })
    
    def calculate_correction_probability(self, indicators: Dict) -> Dict:
        """
        Calculate probability of market correction based on all indicators
        
        Returns values between 1-99% (never 0% or 100% as markets always have 
        uncertainty). Even in perfect conditions, there's a baseline 5-12% 
        probability across timeframes reflecting inherent market risk.
        
        Args:
            indicators: Dict containing all indicator data
            
        Returns:
            Dict with correction probabilities for 3m, 6m, 9m, 12m
        """
        nfci = indicators['nfci']['current'] or 0
        yield_curve = indicators['yield_curve']['current'] or 0
        credit_spread = indicators['credit_spread']['current'] or 1.2
        vix = indicators['vix']['current'] or 15
        dispersion = indicators['dispersion']['current'] or 90
        correlation = indicators['correlation']['current'] or 75
        
        # Scoring system (0-100)
        base_score = 0
        
        # NFCI contribution (0-20 points)
        if nfci > 0:
            if nfci > 0.5:
                base_score += 20
            else:
                base_score += 12
        
        # Yield Curve contribution (0-25 points)
        if yield_curve < 0:  # Inverted
            if yield_curve < -0.5:
                base_score += 25
            else:
                base_score += 15
        
        # Credit Spread contribution (0-20 points)
        # Using ICE BofA BBB spread - typically ranges 1-7%
        if credit_spread > 5.0:
            base_score += 20
        elif credit_spread > 3.0:
            base_score += 12
        
        # VIX contribution (0-15 points)
        if vix > 30:
            base_score += 15
        elif vix > 20:
            base_score += 8
        
        # S&P 500 Dispersion contribution (0-10 points)
        # Lower dispersion = higher crisis risk
        if dispersion < 70:
            base_score += 10
        elif dispersion < 85:
            base_score += 5
        
        # Implied Correlation contribution (0-10 points)
        # COR1M reports correlation as 0-100 percentage
        # Higher correlation = stocks moving together = crisis
        if correlation > 70:
            base_score += 10
        elif correlation > 55:
            base_score += 5
        
        # Time-decay factors - adjusted for more realistic probabilities
        probabilities = {
            '3m': max(5, min(85, round(base_score))),
            '6m': max(8, min(90, round(base_score * 1.15))),
            '9m': max(10, min(92, round(base_score * 1.25))),
            '12m': max(12, min(95, round(base_score * 1.35)))
        }
        
        return probabilities
    
    def fetch_all_indicators(self) -> Dict:
        """
        Fetch all market indicators and calculate correction probability
        
        Returns:
            Complete dataset with all indicators and probabilities
        """
        print("\n" + "="*60)
        print("FETCHING MARKET CORRECTION INDICATORS")
        print("="*60 + "\n")
        
        indicators = {
            'nfci': self.fetch_nfci(),
            'yield_curve': self.fetch_yield_curve(),
            'credit_spread': self.fetch_credit_spread(),
            'vix': self.fetch_vix_yahoo(),  # Try Yahoo first for more current data
            'dispersion': self.fetch_sp500_dispersion(),
            'correlation': self.fetch_implied_correlation()
        }
        
        # Calculate correction probability
        probabilities = self.calculate_correction_probability(indicators)
        
        result = {
            'indicators': indicators,
            'correction_probability': probabilities,
            'timestamp': datetime.now().isoformat(),
            'status': self._get_risk_status(probabilities)
        }
        
        print("\n" + "="*60)
        print("FETCH COMPLETE")
        print("="*60 + "\n")
        
        return result
    
    def _get_risk_status(self, probabilities: Dict) -> Dict:
        """
        Determine overall risk status
        
        Args:
            probabilities: Dict with correction probabilities
            
        Returns:
            Risk status dict
        """
        avg_prob = sum(probabilities.values()) / len(probabilities)
        
        if avg_prob < 30:
            return {'level': 'low', 'text': 'Low Risk', 'color': '#10b981'}
        elif avg_prob < 55:
            return {'level': 'moderate', 'text': 'Moderate Risk', 'color': '#f59e0b'}
        else:
            return {'level': 'high', 'text': 'High Risk', 'color': '#ef4444'}
    
    def save_to_json(self, filename: str = 'market_indicators.json'):
        """
        Fetch all data and save to JSON file
        
        Args:
            filename: Output filename
        """
        data = self.fetch_all_indicators()
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"\nData saved to {filename}")
        return data
    
    def print_summary(self, data: Dict):
        """
        Print a summary of the indicators
        
        Args:
            data: Complete dataset
        """
        print("\n" + "="*60)
        print("MARKET CORRECTION INDICATORS SUMMARY")
        print("="*60 + "\n")
        
        indicators = data['indicators']
        
        print("CURRENT VALUES:")
        print("-" * 60)
        for name, indicator_data in indicators.items():
            current = indicator_data.get('current')
            num_points = len(indicator_data.get('data', []))
            if current is not None:
                print(f"{indicator_data['name']:20s}: {current:>10.2f} ({num_points} data points)")
                if name == 'yield_curve' and indicator_data.get('inverted'):
                    print(f"{'':20s}  ⚠️  INVERTED")
        
        print("\n" + "="*60)
        print("CORRECTION PROBABILITY")
        print("="*60)
        
        probs = data['correction_probability']
        for period, prob in probs.items():
            print(f"{period:10s}: {prob:>3d}%")
        
        status = data['status']
        print(f"\nRisk Level: {status['text']}")
        print("="*60 + "\n")


def main():
    """
    Main execution function
    """
    # Try to read API key from FRED_API_KEY.txt in parent directory
    fred_api_key = None
    api_key_file = os.path.join('..', 'FRED_API_KEY.txt')
    
    if os.path.exists(api_key_file):
        try:
            with open(api_key_file, 'r') as f:
                fred_api_key = f.read().strip()
            print(f"✓ Loaded FRED API key from {api_key_file}")
        except Exception as e:
            print(f"⚠️  Could not read {api_key_file}: {e}")
    else:
        print(f"\nℹ️  No API key file found at {api_key_file}")
        print("   To use real data instead of sample data:")
        print("   1. Get free FRED API key: https://fred.stlouisfed.org/docs/api/api_key.html")
        print("   2. Create FRED_API_KEY.txt in parent directory with your key")
        print("   3. Re-run this script\n")
    
    # Initialize fetcher with API key (or None for sample data)
    fetcher = MarketIndicatorsFetcher(fred_api_key=fred_api_key)
    
    # Fetch all data
    data = fetcher.save_to_json('market_indicators.json')
    
    # Print summary
    fetcher.print_summary(data)
    
    print("\nInstructions for getting real data:")
    print("1. Get free FRED API key: https://fred.stlouisfed.org/docs/api/api_key.html")
    print("2. Install yfinance for VIX: pip install yfinance")
    print("3. Update the script with your API key")
    print("\nData series used:")
    print("  - NFCI: National Financial Conditions Index")
    print("  - T10Y2Y: 10-Year Treasury - 2-Year Treasury Spread")
    print("  - DBAA/DAAA: Corporate Bond Yields (for credit spread)")
    print("  - VIXCLS: CBOE Volatility Index")


if __name__ == '__main__':
    main()
