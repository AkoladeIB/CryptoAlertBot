"""Alert rule engine for evaluating market conditions."""
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from data_fetchers import DataFetcher

logger = logging.getLogger(__name__)


class AlertRule:
    """Base class for alert rules."""

    def __init__(self, rule_config: Dict[str, Any], data_fetcher: DataFetcher):
        """Initialize alert rule.

        Args:
            rule_config: Rule configuration dictionary
            data_fetcher: Data fetcher instance
        """
        self.name = rule_config.get('name', 'Unnamed Rule')
        self.symbol = rule_config.get('symbol')
        self.enabled = rule_config.get('enabled', True)
        self.data_fetcher = data_fetcher
        self.config = rule_config
        self._last_triggered = None
        self._cooldown_minutes = 5  # Prevent spam

    def should_trigger(self) -> bool:
        """Check if alert should trigger. Override in subclasses.

        Returns:
            True if alert should trigger
        """
        return False

    def get_alert_message(self) -> str:
        """Get alert message. Override in subclasses.

        Returns:
            Alert message string
        """
        return f"Alert triggered for {self.symbol}"

    def can_trigger(self) -> bool:
        """Check if enough time has passed since last trigger.

        Returns:
            True if alert can trigger (not in cooldown)
        """
        if self._last_triggered is None:
            return True

        elapsed = (datetime.now() - self._last_triggered).total_seconds() / 60
        return elapsed >= self._cooldown_minutes

    def mark_triggered(self):
        """Mark alert as triggered."""
        self._last_triggered = datetime.now()


class PriceThresholdAlert(AlertRule):
    """Alert when price crosses a threshold."""

    def should_trigger(self) -> bool:
        """Check if price threshold is crossed."""
        if not self.enabled or not self.can_trigger():
            return False

        current_price = self.data_fetcher.get_current_price(self.symbol)
        if current_price is None:
            return False

        threshold = self.config.get('threshold')
        condition = self.config.get('condition', 'above')

        if condition == 'above' and current_price >= threshold:
            self._current_price = current_price
            return True
        elif condition == 'below' and current_price <= threshold:
            self._current_price = current_price
            return True

        return False

    def get_alert_message(self) -> str:
        """Get price threshold alert message."""
        condition = self.config.get('condition', 'above')
        threshold = self.config.get('threshold')
        price = getattr(self, '_current_price', 'N/A')

        return (
            f"🚨 {self.name}\n"
            f"Symbol: {self.symbol}\n"
            f"Current Price: ${price:,.2f}\n"
            f"Condition: {condition.upper()} ${threshold:,.2f}\n"
            f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


class PercentageChangeAlert(AlertRule):
    """Alert when price changes by a percentage within a timeframe."""

    def should_trigger(self) -> bool:
        """Check if percentage change threshold is met."""
        if not self.enabled or not self.can_trigger():
            return False

        timeframe = self.config.get('timeframe', '1h')
        historical_data = self.data_fetcher.get_historical_data(
            self.symbol, timeframe, limit=2
        )

        if len(historical_data) < 2:
            return False

        old_price = historical_data[-2]['close']
        current_price = historical_data[-1]['close']

        percentage_change = ((current_price - old_price) / old_price) * 100

        target_percentage = self.config.get('percentage')
        condition = self.config.get('condition', 'above')

        self._percentage_change = percentage_change
        self._old_price = old_price
        self._current_price = current_price

        if condition == 'above' and percentage_change >= target_percentage:
            return True
        elif condition == 'below' and percentage_change <= target_percentage:
            return True

        return False

    def get_alert_message(self) -> str:
        """Get percentage change alert message."""
        timeframe = self.config.get('timeframe', '1h')
        percentage = getattr(self, '_percentage_change', 0)
        old_price = getattr(self, '_old_price', 0)
        current_price = getattr(self, '_current_price', 0)

        emoji = "📈" if percentage > 0 else "📉"

        return (
            f"{emoji} {self.name}\n"
            f"Symbol: {self.symbol}\n"
            f"Change: {percentage:+.2f}% in {timeframe}\n"
            f"Previous: ${old_price:,.2f}\n"
            f"Current: ${current_price:,.2f}\n"
            f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


class StrategySignalAlert(AlertRule):
    """Alert based on trading strategy signals."""

    def should_trigger(self) -> bool:
        """Check if strategy signal is generated."""
        if not self.enabled or not self.can_trigger():
            return False

        strategy = self.config.get('strategy')

        if strategy == 'rsi_oversold':
            return self._check_rsi_oversold()
        elif strategy == 'rsi_overbought':
            return self._check_rsi_overbought()
        elif strategy == 'ma_crossover':
            return self._check_ma_crossover()

        return False

    def _check_rsi_oversold(self) -> bool:
        """Check for RSI oversold condition."""
        params = self.config.get('parameters', {})
        period = params.get('period', 14)
        threshold = params.get('threshold', 30)

        historical_data = self.data_fetcher.get_historical_data(
            self.symbol, '1h', limit=period + 1
        )

        if len(historical_data) < period + 1:
            return False

        rsi = self._calculate_rsi([d['close'] for d in historical_data], period)

        if rsi and rsi < threshold:
            self._signal_value = rsi
            self._signal_type = f"RSI Oversold (< {threshold})"
            return True

        return False

    def _check_rsi_overbought(self) -> bool:
        """Check for RSI overbought condition."""
        params = self.config.get('parameters', {})
        period = params.get('period', 14)
        threshold = params.get('threshold', 70)

        historical_data = self.data_fetcher.get_historical_data(
            self.symbol, '1h', limit=period + 1
        )

        if len(historical_data) < period + 1:
            return False

        rsi = self._calculate_rsi([d['close'] for d in historical_data], period)

        if rsi and rsi > threshold:
            self._signal_value = rsi
            self._signal_type = f"RSI Overbought (> {threshold})"
            return True

        return False

    def _check_ma_crossover(self) -> bool:
        """Check for moving average crossover."""
        params = self.config.get('parameters', {})
        fast_period = params.get('fast_period', 50)
        slow_period = params.get('slow_period', 200)

        historical_data = self.data_fetcher.get_historical_data(
            self.symbol, '1d', limit=slow_period + 2
        )

        if len(historical_data) < slow_period + 2:
            return False

        closes = [d['close'] for d in historical_data]

        # Current MAs
        fast_ma_current = sum(closes[-fast_period:]) / fast_period
        slow_ma_current = sum(closes[-slow_period:]) / slow_period

        # Previous MAs
        fast_ma_prev = sum(closes[-fast_period-1:-1]) / fast_period
        slow_ma_prev = sum(closes[-slow_period-1:-1]) / slow_period

        # Bullish crossover
        if fast_ma_prev <= slow_ma_prev and fast_ma_current > slow_ma_current:
            self._signal_type = f"Bullish MA Crossover ({fast_period}/{slow_period})"
            self._signal_value = f"Fast: {fast_ma_current:.2f}, Slow: {slow_ma_current:.2f}"
            return True

        # Bearish crossover
        if fast_ma_prev >= slow_ma_prev and fast_ma_current < slow_ma_current:
            self._signal_type = f"Bearish MA Crossover ({fast_period}/{slow_period})"
            self._signal_value = f"Fast: {fast_ma_current:.2f}, Slow: {slow_ma_current:.2f}"
            return True

        return False

    @staticmethod
    def _calculate_rsi(prices: List[float], period: int = 14) -> Optional[float]:
        """Calculate RSI indicator.

        Args:
            prices: List of closing prices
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

    def get_alert_message(self) -> str:
        """Get strategy signal alert message."""
        signal_type = getattr(self, '_signal_type', 'Unknown')
        signal_value = getattr(self, '_signal_value', 'N/A')

        return (
            f"💡 {self.name}\n"
            f"Symbol: {self.symbol}\n"
            f"Signal: {signal_type}\n"
            f"Value: {signal_value}\n"
            f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


class AlertEngine:
    """Main alert engine that evaluates all rules."""

    def __init__(self, config: Dict[str, Any], data_fetchers: Dict[str, DataFetcher]):
        """Initialize alert engine.

        Args:
            config: Configuration dictionary
            data_fetchers: Dictionary of data fetchers by source
        """
        self.config = config
        self.data_fetchers = data_fetchers
        self.rules = self._create_rules()

    def _create_rules(self) -> List[AlertRule]:
        """Create alert rules from configuration.

        Returns:
            List of AlertRule instances
        """
        rules = []
        alert_rules_config = self.config.get('alert_rules', [])

        for rule_config in alert_rules_config:
            if not rule_config.get('enabled', False):
                continue

            source = rule_config.get('source', 'binance')
            data_fetcher = self.data_fetchers.get(source)

            if data_fetcher is None:
                logger.warning(f"No data fetcher for source: {source}")
                continue

            rule_type = rule_config.get('type')

            if rule_type == 'price_threshold':
                rules.append(PriceThresholdAlert(rule_config, data_fetcher))
            elif rule_type == 'percentage_change':
                rules.append(PercentageChangeAlert(rule_config, data_fetcher))
            elif rule_type == 'strategy_signal':
                rules.append(StrategySignalAlert(rule_config, data_fetcher))
            else:
                logger.warning(f"Unknown rule type: {rule_type}")

        return rules

    def check_alerts(self) -> List[Dict[str, str]]:
        """Check all alert rules and return triggered alerts.

        Returns:
            List of triggered alert dictionaries
        """
        triggered_alerts = []

        for rule in self.rules:
            try:
                if rule.should_trigger():
                    alert = {
                        'name': rule.name,
                        'symbol': rule.symbol,
                        'message': rule.get_alert_message(),
                    }
                    triggered_alerts.append(alert)
                    rule.mark_triggered()
                    logger.info(f"Alert triggered: {rule.name}")
            except Exception as e:
                logger.error(f"Error checking rule {rule.name}: {e}")

        return triggered_alerts
