import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import pytz
import streamlit as st

class MarketDataManager:
    def __init__(self):
        self.markets = {
            'United States': {
                'symbol': '^GSPC',  # S&P 500
                'name': 'S&P 500',
                'timezone': 'America/New_York',
                'lat': 40.7128,
                'lon': -74.0060,
                'open_time': '09:30',
                'close_time': '16:00'
            },
            'United Kingdom': {
                'symbol': '^FTSE',  # FTSE 100
                'name': 'FTSE 100',
                'timezone': 'Europe/London',
                'lat': 51.5074,
                'lon': -0.1278,
                'open_time': '08:00',
                'close_time': '16:30'
            },
            'Japan': {
                'symbol': '^N225',  # Nikkei 225
                'name': 'Nikkei 225',
                'timezone': 'Asia/Tokyo',
                'lat': 35.6762,
                'lon': 139.6503,
                'open_time': '09:00',
                'close_time': '15:00'
            },
            'Germany': {
                'symbol': '^GDAXI',  # DAX
                'name': 'DAX',
                'timezone': 'Europe/Berlin',
                'lat': 52.5200,
                'lon': 13.4050,
                'open_time': '09:00',
                'close_time': '17:30'
            },
            'France': {
                'symbol': '^FCHI',  # CAC 40
                'name': 'CAC 40',
                'timezone': 'Europe/Paris',
                'lat': 48.8566,
                'lon': 2.3522,
                'open_time': '09:00',
                'close_time': '17:30'
            },
            'Canada': {
                'symbol': '^GSPTSE',  # TSX
                'name': 'TSX Composite',
                'timezone': 'America/Toronto',
                'lat': 43.6532,
                'lon': -79.3832,
                'open_time': '09:30',
                'close_time': '16:00'
            },
            'Australia': {
                'symbol': '^AXJO',  # ASX 200
                'name': 'ASX 200',
                'timezone': 'Australia/Sydney',
                'lat': -33.8688,
                'lon': 151.2093,
                'open_time': '10:00',
                'close_time': '16:00'
            },
            'Hong Kong': {
                'symbol': '^HSI',  # Hang Seng
                'name': 'Hang Seng',
                'timezone': 'Asia/Hong_Kong',
                'lat': 22.3193,
                'lon': 114.1694,
                'open_time': '09:30',
                'close_time': '16:00'
            },
            'India': {
                'symbol': '^NSEI',  # Nifty 50
                'name': 'Nifty 50',
                'timezone': 'Asia/Kolkata',
                'lat': 19.0760,
                'lon': 72.8777,
                'open_time': '09:15',
                'close_time': '15:30'
            },
            'South Korea': {
                'symbol': '^KS11',  # KOSPI
                'name': 'KOSPI',
                'timezone': 'Asia/Seoul',
                'lat': 37.5665,
                'lon': 126.9780,
                'open_time': '09:00',
                'close_time': '15:30'
            },
            'Brazil': {
                'symbol': '^BVSP',  # Bovespa
                'name': 'Bovespa',
                'timezone': 'America/Sao_Paulo',
                'lat': -23.5505,
                'lon': -46.6333,
                'open_time': '10:00',
                'close_time': '17:00'
            },
            'China': {
                'symbol': '000001.SS',  # Shanghai Composite
                'name': 'Shanghai Composite',
                'timezone': 'Asia/Shanghai',
                'lat': 31.2304,
                'lon': 121.4737,
                'open_time': '09:30',
                'close_time': '15:00'
            }
        }
    
    @st.cache_data(ttl=300)  # Cache for 5 minutes
    def get_market_data(_self, symbol):
        """Get market data for a specific symbol"""
        try:
            ticker = yf.Ticker(symbol)
            
            # Get historical data for trend calculation
            hist = ticker.history(period="1y")
            if hist.empty:
                return None
            
            # Get current price and change
            close_prices = hist['Close']
            current_price = close_prices.iloc[-1]
            prev_close = close_prices.iloc[-2] if len(close_prices) >= 2 else current_price
            change_percent = ((current_price - prev_close) / prev_close) * 100
            
            # Calculate 50-day moving average trend
            if len(hist) >= 50:
                close_series = hist['Close']
                ma_50 = close_series.rolling(window=50).mean().iloc[-1]
                ma_trend = "Bullish" if current_price > ma_50 else "Bearish"
            else:
                ma_trend = "Insufficient Data"
            
            return {
                'current_price': current_price,
                'change_percent': change_percent,
                'ma_trend': ma_trend
            }
            
        except Exception as e:
            st.error(f"Error fetching data for {symbol}: {str(e)}")
            return None
    
    def get_weather_emoji(self, change_percent):
        """Convert percentage change to weather emoji"""
        if change_percent > 2:
            return "☀️"  # Significant rise
        elif change_percent > -0.5:
            return "⛅"  # Slight movement
        elif change_percent > -2:
            return "🌧️"  # Drop
        else:
            return "⚡"  # Sharp fall
    
    def is_market_open(self, timezone_str, open_time, close_time):
        """Check if market is currently open"""
        try:
            tz = pytz.timezone(timezone_str)
            local_time = datetime.now(tz)
            
            # Convert open/close times to datetime objects
            open_dt = datetime.strptime(open_time, "%H:%M").time()
            close_dt = datetime.strptime(close_time, "%H:%M").time()
            current_time = local_time.time()
            
            # Check if current time is between open and close
            # Handle markets that close the next day
            if open_dt <= close_dt:
                is_open = open_dt <= current_time <= close_dt
            else:
                is_open = current_time >= open_dt or current_time <= close_dt
            
            # Check if it's a weekday (markets typically closed on weekends)
            is_weekday = local_time.weekday() < 5
            
            return is_open and is_weekday
            
        except Exception:
            return False
    
    def get_local_time(self, timezone_str):
        """Get local time for a timezone"""
        try:
            tz = pytz.timezone(timezone_str)
            local_time = datetime.now(tz)
            return local_time.strftime("%H:%M %Z")
        except Exception:
            return "N/A"
    
    def get_all_market_data(self):
        """Get data for all markets"""
        market_data = []
        
        for country, info in self.markets.items():
            data = self.get_market_data(info['symbol'])
            
            if data:
                market_status = "Open" if self.is_market_open(
                    info['timezone'], info['open_time'], info['close_time']
                ) else "Closed"
                
                local_time = self.get_local_time(info['timezone'])
                
                market_info = {
                    'country': country,
                    'index_name': info['name'],
                    'symbol': info['symbol'],
                    'current_price': data['current_price'],
                    'change_percent': data['change_percent'],
                    'ma_trend': data['ma_trend'],
                    'weather_emoji': self.get_weather_emoji(data['change_percent']),
                    'market_status': market_status,
                    'local_time': local_time,
                    'latitude': info['lat'],
                    'longitude': info['lon'],
                    'timezone': info['timezone']
                }
                
                market_data.append(market_info)
        
        return pd.DataFrame(market_data)
