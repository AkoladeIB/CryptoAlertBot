"""Trading strategy signals and indicators."""
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class Signal:
    """Trading signal data class."""
    timestamp: int
    signal_type: str  # 'buy', 'sell', 'neutral'
    strength: float  # 0.0 to 1.0
    indicator: str
    price: float
    details: str


class TechnicalIndicators:
    """Collection of technical analysis indicators."""

    @staticmethod
    def calculate_sma(prices: List[float], period: int) -> Optional[float]:
        """Calculate Simple Moving Average.

        Args:
            prices: List of prices
            period: Period for SMA

        Returns:
            SMA value or None
        """
        if len(prices) < period:
            return None
        return sum(prices[-period:]) / period

    @staticmethod
    def calculate_ema(prices: List[float], period: int) -> Optional[float]:
        """Calculate Exponential Moving Average.

        Args:
            prices: List of prices
            period: Period for EMA

        Returns:
            EMA value or None
        """
        if len(prices) < period:
            return None

        multiplier = 2 / (period + 1)
        ema = sum(prices[:period]) / period  # Start with SMA

        for price in prices[period:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))

        return ema

    @staticmethod
    def calculate_rsi(prices: List[float], period: int = 14) -> Optional[float]:
        """Calculate Relative Strength Index.

        Args:
            prices: List of prices
            period: RSI period

        Returns:
            RSI value or None
        """
        if len(prices) < period + 1:
            return None

        gains = []
        losses = []

        for i in range(1, len(prices)):
            change = prices[i] - prices[i - 1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))

        if len(gains) < period:
            return None

        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period

        if avg_loss == 0:
            return 100

        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

        return rsi

    @staticmethod
    def calculate_macd(prices: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Optional[Tuple[float, float, float]]:
        """Calculate MACD (Moving Average Convergence Divergence).

        Args:
            prices: List of prices
            fast: Fast EMA period
            slow: Slow EMA period
            signal: Signal line period

        Returns:
            Tuple of (MACD line, Signal line, Histogram) or None
        """
        if len(prices) < slow + signal:
            return None

        # Calculate EMAs
        fast_ema = TechnicalIndicators.calculate_ema(prices, fast)
        slow_ema = TechnicalIndicators.calculate_ema(prices, slow)

        if fast_ema is None or slow_ema is None:
            return None

        # MACD line
        macd_line = fast_ema - slow_ema

        # Calculate signal line (EMA of MACD line)
        # For simplicity, we'll use the last 'signal' MACD values
        macd_values = []
        for i in range(len(prices) - signal, len(prices)):
            f_ema = TechnicalIndicators.calculate_ema(prices[:i+1], fast)
            s_ema = TechnicalIndicators.calculate_ema(prices[:i+1], slow)
            if f_ema and s_ema:
                macd_values.append(f_ema - s_ema)

        if len(macd_values) < signal:
            return None

        signal_line = sum(macd_values[-signal:]) / signal
        histogram = macd_line - signal_line

        return macd_line, signal_line, histogram

    @staticmethod
    def calculate_bollinger_bands(prices: List[float], period: int = 20, std_dev: float = 2.0) -> Optional[Tuple[float, float, float]]:
        """Calculate Bollinger Bands.

        Args:
            prices: List of prices
            period: Period for moving average
            std_dev: Number of standard deviations

        Returns:
            Tuple of (upper band, middle band, lower band) or None
        """
        if len(prices) < period:
            return None

        recent_prices = prices[-period:]
        middle_band = sum(recent_prices) / period

        # Calculate standard deviation
        variance = sum((p - middle_band) ** 2 for p in recent_prices) / period
        std = variance ** 0.5

        upper_band = middle_band + (std_dev * std)
        lower_band = middle_band - (std_dev * std)

        return upper_band, middle_band, lower_band


class Strategy:
    """Base strategy class."""

    def __init__(self, name: str):
        """Initialize strategy.

        Args:
            name: Strategy name
        """
        self.name = name

    def analyze(self, historical_data: List[Dict]) -> Optional[Signal]:
        """Analyze data and generate signal.

        Args:
            historical_data: List of OHLCV dictionaries

        Returns:
            Signal object or None
        """
        return None


class RSIStrategy(Strategy):
    """RSI-based trading strategy."""

    def __init__(self, period: int = 14, oversold: int = 30, overbought: int = 70):
        """Initialize RSI strategy.

        Args:
            period: RSI period
            oversold: Oversold threshold
            overbought: Overbought threshold
        """
        super().__init__("RSI Strategy")
        self.period = period
        self.oversold = oversold
        self.overbought = overbought

    def analyze(self, historical_data: List[Dict]) -> Optional[Signal]:
        """Analyze RSI and generate signal."""
        if len(historical_data) < self.period + 1:
            return None

        closes = [d['close'] for d in historical_data]
        rsi = TechnicalIndicators.calculate_rsi(closes, self.period)

        if rsi is None:
            return None

        current_price = closes[-1]
        timestamp = historical_data[-1]['timestamp']

        if rsi < self.oversold:
            return Signal(
                timestamp=timestamp,
                signal_type='buy',
                strength=min((self.oversold - rsi) / self.oversold, 1.0),
                indicator='RSI',
                price=current_price,
                details=f"RSI {rsi:.2f} is oversold (< {self.oversold})"
            )
        elif rsi > self.overbought:
            return Signal(
                timestamp=timestamp,
                signal_type='sell',
                strength=min((rsi - self.overbought) / (100 - self.overbought), 1.0),
                indicator='RSI',
                price=current_price,
                details=f"RSI {rsi:.2f} is overbought (> {self.overbought})"
            )

        return Signal(
            timestamp=timestamp,
            signal_type='neutral',
            strength=0.0,
            indicator='RSI',
            price=current_price,
            details=f"RSI {rsi:.2f} is neutral"
        )


class MACrossoverStrategy(Strategy):
    """Moving Average Crossover strategy."""

    def __init__(self, fast_period: int = 50, slow_period: int = 200):
        """Initialize MA Crossover strategy.

        Args:
            fast_period: Fast MA period
            slow_period: Slow MA period
        """
        super().__init__("MA Crossover Strategy")
        self.fast_period = fast_period
        self.slow_period = slow_period

    def analyze(self, historical_data: List[Dict]) -> Optional[Signal]:
        """Analyze MA crossover and generate signal."""
        if len(historical_data) < self.slow_period + 2:
            return None

        closes = [d['close'] for d in historical_data]

        # Current MAs
        fast_ma = TechnicalIndicators.calculate_sma(closes, self.fast_period)
        slow_ma = TechnicalIndicators.calculate_sma(closes, self.slow_period)

        # Previous MAs
        fast_ma_prev = TechnicalIndicators.calculate_sma(closes[:-1], self.fast_period)
        slow_ma_prev = TechnicalIndicators.calculate_sma(closes[:-1], self.slow_period)

        if None in [fast_ma, slow_ma, fast_ma_prev, slow_ma_prev]:
            return None

        current_price = closes[-1]
        timestamp = historical_data[-1]['timestamp']

        # Bullish crossover
        if fast_ma_prev <= slow_ma_prev and fast_ma > slow_ma:
            return Signal(
                timestamp=timestamp,
                signal_type='buy',
                strength=0.8,
                indicator='MA Crossover',
                price=current_price,
                details=f"Bullish crossover: Fast MA ({self.fast_period}) crossed above Slow MA ({self.slow_period})"
            )

        # Bearish crossover
        if fast_ma_prev >= slow_ma_prev and fast_ma < slow_ma:
            return Signal(
                timestamp=timestamp,
                signal_type='sell',
                strength=0.8,
                indicator='MA Crossover',
                price=current_price,
                details=f"Bearish crossover: Fast MA ({self.fast_period}) crossed below Slow MA ({self.slow_period})"
            )

        return Signal(
            timestamp=timestamp,
            signal_type='neutral',
            strength=0.0,
            indicator='MA Crossover',
            price=current_price,
            details="No crossover detected"
        )


class BollingerBandsStrategy(Strategy):
    """Bollinger Bands strategy."""

    def __init__(self, period: int = 20, std_dev: float = 2.0):
        """Initialize Bollinger Bands strategy.

        Args:
            period: Period for moving average
            std_dev: Number of standard deviations
        """
        super().__init__("Bollinger Bands Strategy")
        self.period = period
        self.std_dev = std_dev

    def analyze(self, historical_data: List[Dict]) -> Optional[Signal]:
        """Analyze Bollinger Bands and generate signal."""
        if len(historical_data) < self.period:
            return None

        closes = [d['close'] for d in historical_data]
        bands = TechnicalIndicators.calculate_bollinger_bands(closes, self.period, self.std_dev)

        if bands is None:
            return None

        upper_band, middle_band, lower_band = bands
        current_price = closes[-1]
        timestamp = historical_data[-1]['timestamp']

        # Price touching or below lower band - potential buy
        if current_price <= lower_band:
            distance = (lower_band - current_price) / lower_band
            return Signal(
                timestamp=timestamp,
                signal_type='buy',
                strength=min(distance * 10, 1.0),
                indicator='Bollinger Bands',
                price=current_price,
                details=f"Price ${current_price:.2f} at/below lower band ${lower_band:.2f}"
            )

        # Price touching or above upper band - potential sell
        if current_price >= upper_band:
            distance = (current_price - upper_band) / upper_band
            return Signal(
                timestamp=timestamp,
                signal_type='sell',
                strength=min(distance * 10, 1.0),
                indicator='Bollinger Bands',
                price=current_price,
                details=f"Price ${current_price:.2f} at/above upper band ${upper_band:.2f}"
            )

        return Signal(
            timestamp=timestamp,
            signal_type='neutral',
            strength=0.0,
            indicator='Bollinger Bands',
            price=current_price,
            details="Price within bands"
        )


class StrategyManager:
    """Manager for multiple trading strategies."""

    def __init__(self):
        """Initialize strategy manager."""
        self.strategies = {}

    def add_strategy(self, key: str, strategy: Strategy):
        """Add a strategy.

        Args:
            key: Strategy identifier
            strategy: Strategy instance
        """
        self.strategies[key] = strategy
        logger.info(f"Added strategy: {strategy.name}")

    def analyze_all(self, historical_data: List[Dict]) -> Dict[str, Optional[Signal]]:
        """Run all strategies and return signals.

        Args:
            historical_data: List of OHLCV dictionaries

        Returns:
            Dictionary of signals by strategy key
        """
        signals = {}
        for key, strategy in self.strategies.items():
            try:
                signal = strategy.analyze(historical_data)
                signals[key] = signal
            except Exception as e:
                logger.error(f"Error analyzing with {strategy.name}: {e}")
                signals[key] = None

        return signals

    def get_consensus_signal(self, historical_data: List[Dict]) -> Optional[Signal]:
        """Get consensus signal from all strategies.

        Args:
            historical_data: List of OHLCV dictionaries

        Returns:
            Consensus signal or None
        """
        signals = self.analyze_all(historical_data)

        buy_count = sum(1 for s in signals.values() if s and s.signal_type == 'buy')
        sell_count = sum(1 for s in signals.values() if s and s.signal_type == 'sell')
        total_strategies = len(self.strategies)

        if buy_count > total_strategies / 2:
            avg_strength = sum(s.strength for s in signals.values() if s and s.signal_type == 'buy') / buy_count
            return Signal(
                timestamp=historical_data[-1]['timestamp'],
                signal_type='buy',
                strength=avg_strength,
                indicator='Consensus',
                price=historical_data[-1]['close'],
                details=f"{buy_count}/{total_strategies} strategies suggest BUY"
            )
        elif sell_count > total_strategies / 2:
            avg_strength = sum(s.strength for s in signals.values() if s and s.signal_type == 'sell') / sell_count
            return Signal(
                timestamp=historical_data[-1]['timestamp'],
                signal_type='sell',
                strength=avg_strength,
                indicator='Consensus',
                price=historical_data[-1]['close'],
                details=f"{sell_count}/{total_strategies} strategies suggest SELL"
            )

        return None
