"""Data fetchers for crypto and stock market data."""
import time
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging

try:
    from binance.client import Client
    from binance.exceptions import BinanceAPIException
except ImportError:
    Client = None
    BinanceAPIException = Exception

try:
    import yfinance as yf
except ImportError:
    yf = None

try:
    import requests
except ImportError:
    requests = None

logger = logging.getLogger(__name__)


class DataFetcher(ABC):
    """Abstract base class for data fetchers."""

    @abstractmethod
    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a symbol."""
        pass

    @abstractmethod
    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[Dict]:
        """Get historical price data."""
        pass


class BinanceDataFetcher(DataFetcher):
    """Fetcher for Binance cryptocurrency data."""

    def __init__(self, api_key: str, api_secret: str, testnet: bool = False, market_type: str = "spot"):
        """Initialize Binance client.

        Args:
            api_key: Binance API key
            api_secret: Binance API secret
            testnet: Use testnet (default: False)
            market_type: "spot" or "futures" (default: "spot")
        """
        if Client is None:
            raise ImportError("python-binance is not installed. Install it with: pip install python-binance")

        self.testnet = testnet
        self.market_type = market_type.lower()

        # Initialize client with testnet URLs if enabled
        if testnet:
            if self.market_type == "futures":
                # Futures Testnet
                self.client = Client(api_key, api_secret, testnet=True)
                self.client.API_URL = 'https://testnet.binancefuture.com/fapi'
                logger.info("Initialized Binance Futures Testnet client")
            else:
                # Spot Testnet
                self.client = Client(api_key, api_secret, testnet=True)
                logger.info("Initialized Binance Spot Testnet client")
        else:
            # Production
            self.client = Client(api_key, api_secret)
            if self.market_type == "futures":
                logger.info("Initialized Binance Futures Production client")
            else:
                logger.info("Initialized Binance Spot Production client")

        self._price_cache = {}
        self._cache_duration = 5  # seconds

    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a cryptocurrency.

        Args:
            symbol: Trading pair symbol (e.g., 'BTCUSDT')

        Returns:
            Current price or None if error
        """
        # Check cache
        cache_key = f"{symbol}_price"
        if cache_key in self._price_cache:
            cached_time, cached_price = self._price_cache[cache_key]
            if time.time() - cached_time < self._cache_duration:
                return cached_price

        try:
            if self.market_type == "futures":
                # For futures, use futures ticker
                ticker = self.client.futures_symbol_ticker(symbol=symbol)
            else:
                # For spot, use spot ticker
                ticker = self.client.get_symbol_ticker(symbol=symbol)

            price = float(ticker['price'])
            self._price_cache[cache_key] = (time.time(), price)
            return price
        except BinanceAPIException as e:
            logger.error(f"Binance API error for {symbol}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error fetching price for {symbol}: {e}")
            return None

    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[Dict]:
        """Get historical kline/candlestick data.

        Args:
            symbol: Trading pair symbol
            timeframe: Timeframe (1m, 5m, 15m, 1h, 4h, 1d, etc.)
            limit: Number of data points to fetch

        Returns:
            List of OHLCV data dictionaries
        """
        timeframe_map = {
            '1m': Client.KLINE_INTERVAL_1MINUTE,
            '5m': Client.KLINE_INTERVAL_5MINUTE,
            '15m': Client.KLINE_INTERVAL_15MINUTE,
            '1h': Client.KLINE_INTERVAL_1HOUR,
            '4h': Client.KLINE_INTERVAL_4HOUR,
            '1d': Client.KLINE_INTERVAL_1DAY,
        }

        interval = timeframe_map.get(timeframe, Client.KLINE_INTERVAL_1HOUR)

        try:
            if self.market_type == "futures":
                # For futures, use futures klines
                klines = self.client.futures_klines(symbol=symbol, interval=interval, limit=limit)
            else:
                # For spot, use spot klines
                klines = self.client.get_klines(symbol=symbol, interval=interval, limit=limit)

            return [
                {
                    'timestamp': k[0],
                    'open': float(k[1]),
                    'high': float(k[2]),
                    'low': float(k[3]),
                    'close': float(k[4]),
                    'volume': float(k[5]),
                }
                for k in klines
            ]
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            return []


class YahooFinanceDataFetcher(DataFetcher):
    """Fetcher for Yahoo Finance stock data."""

    def __init__(self):
        """Initialize Yahoo Finance fetcher."""
        if yf is None:
            raise ImportError("yfinance is not installed. Install it with: pip install yfinance")

        self._price_cache = {}
        self._cache_duration = 5  # seconds

    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a stock.

        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL')

        Returns:
            Current price or None if error
        """
        # Check cache
        cache_key = f"{symbol}_price"
        if cache_key in self._price_cache:
            cached_time, cached_price = self._price_cache[cache_key]
            if time.time() - cached_time < self._cache_duration:
                return cached_price

        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period='1d', interval='1m')
            if not data.empty:
                price = float(data['Close'].iloc[-1])
                self._price_cache[cache_key] = (time.time(), price)
                return price
            return None
        except Exception as e:
            logger.error(f"Error fetching price for {symbol}: {e}")
            return None

    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[Dict]:
        """Get historical stock data.

        Args:
            symbol: Stock ticker symbol
            timeframe: Timeframe (1m, 5m, 15m, 1h, 1d, etc.)
            limit: Number of data points to fetch

        Returns:
            List of OHLCV data dictionaries
        """
        timeframe_map = {
            '1m': ('5d', '1m'),
            '5m': ('1mo', '5m'),
            '15m': ('1mo', '15m'),
            '1h': ('3mo', '1h'),
            '1d': ('2y', '1d'),
        }

        period, interval = timeframe_map.get(timeframe, ('3mo', '1h'))

        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)

            if data.empty:
                return []

            # Get last 'limit' rows
            data = data.tail(limit)

            return [
                {
                    'timestamp': int(index.timestamp() * 1000),
                    'open': float(row['Open']),
                    'high': float(row['High']),
                    'low': float(row['Low']),
                    'close': float(row['Close']),
                    'volume': float(row['Volume']),
                }
                for index, row in data.iterrows()
            ]
        except Exception as e:
            logger.error(f"Error fetching historical data for {symbol}: {e}")
            return []


class OANDADataFetcher(DataFetcher):
    """Fetcher for OANDA forex data."""

    def __init__(self, api_key: str, account_type: str = "practice"):
        """Initialize OANDA client.

        Args:
            api_key: OANDA API key
            account_type: "practice" or "live"
        """
        if requests is None:
            raise ImportError("requests is not installed. Install it with: pip install requests")

        self.api_key = api_key
        self.account_type = account_type.lower()

        if self.account_type == "practice":
            self.base_url = "https://api-fxpractice.oanda.com/v3"
        else:
            self.base_url = "https://api-fxtrade.oanda.com/v3"

        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        self._price_cache = {}
        self._cache_duration = 5

        logger.info(f"Initialized OANDA {account_type} client")

    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price for a forex pair.

        Args:
            symbol: Instrument name (e.g., 'EUR_USD', 'GBP_USD')

        Returns:
            Current price or None if error
        """
        # Check cache
        cache_key = f"{symbol}_price"
        if cache_key in self._price_cache:
            cached_time, cached_price = self._price_cache[cache_key]
            if time.time() - cached_time < self._cache_duration:
                return cached_price

        try:
            url = f"{self.base_url}/instruments/{symbol}/candles"
            params = {
                "count": 1,
                "granularity": "M1"
            }
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            if data.get('candles'):
                price = float(data['candles'][0]['mid']['c'])
                self._price_cache[cache_key] = (time.time(), price)
                return price

            return None
        except Exception as e:
            logger.error(f"Error fetching OANDA price for {symbol}: {e}")
            return None

    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[Dict]:
        """Get historical forex data.

        Args:
            symbol: Instrument name
            timeframe: Timeframe (1m, 5m, 15m, 1h, 4h, 1d)
            limit: Number of data points to fetch

        Returns:
            List of OHLCV data dictionaries
        """
        timeframe_map = {
            '1m': 'M1',
            '5m': 'M5',
            '15m': 'M15',
            '1h': 'H1',
            '4h': 'H4',
            '1d': 'D',
        }

        granularity = timeframe_map.get(timeframe, 'H1')

        try:
            url = f"{self.base_url}/instruments/{symbol}/candles"
            params = {
                "count": limit,
                "granularity": granularity,
                "price": "M"  # Midpoint prices
            }
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            return [
                {
                    'timestamp': int(datetime.fromisoformat(candle['time'].replace('Z', '+00:00')).timestamp() * 1000),
                    'open': float(candle['mid']['o']),
                    'high': float(candle['mid']['h']),
                    'low': float(candle['mid']['l']),
                    'close': float(candle['mid']['c']),
                    'volume': float(candle.get('volume', 0)),
                }
                for candle in data.get('candles', [])
                if candle.get('complete', False)
            ]
        except Exception as e:
            logger.error(f"Error fetching OANDA historical data for {symbol}: {e}")
            return []


class TwelveDataFetcher(DataFetcher):
    """Fetcher for TwelveData stock/crypto/forex data."""

    def __init__(self, api_key: str):
        """Initialize TwelveData client.

        Args:
            api_key: TwelveData API key
        """
        if requests is None:
            raise ImportError("requests is not installed. Install it with: pip install requests")

        self.api_key = api_key
        self.base_url = "https://api.twelvedata.com"

        self._price_cache = {}
        self._cache_duration = 5

        logger.info("Initialized TwelveData client")

    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price.

        Args:
            symbol: Symbol (e.g., 'AAPL', 'BTC/USD', 'EUR/USD')

        Returns:
            Current price or None if error
        """
        # Check cache
        cache_key = f"{symbol}_price"
        if cache_key in self._price_cache:
            cached_time, cached_price = self._price_cache[cache_key]
            if time.time() - cached_time < self._cache_duration:
                return cached_price

        try:
            url = f"{self.base_url}/price"
            params = {
                "symbol": symbol,
                "apikey": self.api_key
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            if 'price' in data:
                price = float(data['price'])
                self._price_cache[cache_key] = (time.time(), price)
                return price

            return None
        except Exception as e:
            logger.error(f"Error fetching TwelveData price for {symbol}: {e}")
            return None

    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[Dict]:
        """Get historical data.

        Args:
            symbol: Symbol
            timeframe: Timeframe (1m, 5m, 15m, 1h, 4h, 1d)
            limit: Number of data points to fetch

        Returns:
            List of OHLCV data dictionaries
        """
        timeframe_map = {
            '1m': '1min',
            '5m': '5min',
            '15m': '15min',
            '1h': '1h',
            '4h': '4h',
            '1d': '1day',
        }

        interval = timeframe_map.get(timeframe, '1h')

        try:
            url = f"{self.base_url}/time_series"
            params = {
                "symbol": symbol,
                "interval": interval,
                "outputsize": limit,
                "apikey": self.api_key
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if 'values' not in data:
                return []

            # Reverse to get chronological order
            values = list(reversed(data['values']))

            return [
                {
                    'timestamp': int(datetime.fromisoformat(item['datetime']).timestamp() * 1000),
                    'open': float(item['open']),
                    'high': float(item['high']),
                    'low': float(item['low']),
                    'close': float(item['close']),
                    'volume': float(item.get('volume', 0)),
                }
                for item in values
            ]
        except Exception as e:
            logger.error(f"Error fetching TwelveData historical data for {symbol}: {e}")
            return []


class AlphaVantageDataFetcher(DataFetcher):
    """Fetcher for Alpha Vantage stock/crypto/forex data."""

    def __init__(self, api_key: str):
        """Initialize Alpha Vantage client.

        Args:
            api_key: Alpha Vantage API key
        """
        if requests is None:
            raise ImportError("requests is not installed. Install it with: pip install requests")

        self.api_key = api_key
        self.base_url = "https://www.alphavantage.co/query"

        self._price_cache = {}
        self._cache_duration = 60  # Alpha Vantage has strict rate limits

        logger.info("Initialized Alpha Vantage client")

    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price.

        Args:
            symbol: Symbol (e.g., 'AAPL', 'IBM')

        Returns:
            Current price or None if error
        """
        # Check cache
        cache_key = f"{symbol}_price"
        if cache_key in self._price_cache:
            cached_time, cached_price = self._price_cache[cache_key]
            if time.time() - cached_time < self._cache_duration:
                return cached_price

        try:
            params = {
                "function": "GLOBAL_QUOTE",
                "symbol": symbol,
                "apikey": self.api_key
            }
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()
            if 'Global Quote' in data and '05. price' in data['Global Quote']:
                price = float(data['Global Quote']['05. price'])
                self._price_cache[cache_key] = (time.time(), price)
                return price

            return None
        except Exception as e:
            logger.error(f"Error fetching Alpha Vantage price for {symbol}: {e}")
            return None

    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[Dict]:
        """Get historical data.

        Args:
            symbol: Symbol
            timeframe: Timeframe (1d only for free tier)
            limit: Number of data points to fetch

        Returns:
            List of OHLCV data dictionaries
        """
        try:
            # Alpha Vantage free tier mainly supports daily data
            params = {
                "function": "TIME_SERIES_DAILY",
                "symbol": symbol,
                "outputsize": "compact" if limit <= 100 else "full",
                "apikey": self.api_key
            }
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if 'Time Series (Daily)' not in data:
                return []

            time_series = data['Time Series (Daily)']
            dates = sorted(time_series.keys(), reverse=True)[:limit]
            dates.reverse()  # Chronological order

            return [
                {
                    'timestamp': int(datetime.strptime(date, '%Y-%m-%d').timestamp() * 1000),
                    'open': float(time_series[date]['1. open']),
                    'high': float(time_series[date]['2. high']),
                    'low': float(time_series[date]['3. low']),
                    'close': float(time_series[date]['4. close']),
                    'volume': float(time_series[date]['5. volume']),
                }
                for date in dates
            ]
        except Exception as e:
            logger.error(f"Error fetching Alpha Vantage historical data for {symbol}: {e}")
            return []


class DataFetcherFactory:
    """Factory for creating data fetchers."""

    @staticmethod
    def create_fetcher(source: str, config: Dict) -> DataFetcher:
        """Create appropriate data fetcher based on source.

        Args:
            source: Data source ('binance', 'yahoo', 'oanda', 'twelvedata', 'alphavantage')
            config: Configuration dictionary

        Returns:
            DataFetcher instance
        """
        if source == 'binance':
            binance_config = config.get('binance', {})
            api_key = binance_config.get('api_key')
            api_secret = binance_config.get('api_secret')
            testnet = binance_config.get('testnet', False)
            market_type = binance_config.get('market_type', 'spot')
            return BinanceDataFetcher(api_key, api_secret, testnet=testnet, market_type=market_type)
        elif source == 'yahoo':
            return YahooFinanceDataFetcher()
        elif source == 'oanda':
            oanda_config = config.get('oanda', {})
            api_key = oanda_config.get('api_key')
            account_type = oanda_config.get('account_type', 'practice')
            return OANDADataFetcher(api_key, account_type=account_type)
        elif source == 'twelvedata':
            twelvedata_config = config.get('twelvedata', {})
            api_key = twelvedata_config.get('api_key')
            return TwelveDataFetcher(api_key)
        elif source == 'alphavantage':
            alphavantage_config = config.get('alphavantage', {})
            api_key = alphavantage_config.get('api_key')
            return AlphaVantageDataFetcher(api_key)
        else:
            raise ValueError(f"Unknown data source: {source}")
