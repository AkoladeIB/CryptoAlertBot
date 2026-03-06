"""Backtesting engine for testing strategies on historical data."""
import logging
from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass, field
from strategies import Strategy, Signal

logger = logging.getLogger(__name__)


@dataclass
class Trade:
    """Represents a single trade."""
    entry_time: int
    entry_price: float
    exit_time: Optional[int] = None
    exit_price: Optional[float] = None
    position_type: str = 'long'  # 'long' or 'short'
    size: float = 1.0
    profit_loss: float = 0.0
    profit_loss_pct: float = 0.0
    signal: Optional[Signal] = None


@dataclass
class BacktestResult:
    """Results from a backtest run."""
    strategy_name: str
    symbol: str
    start_date: str
    end_date: str
    initial_capital: float
    final_capital: float
    total_return: float
    total_return_pct: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    max_drawdown: float
    sharpe_ratio: float
    trades: List[Trade] = field(default_factory=list)

    def __str__(self) -> str:
        """String representation of results."""
        return f"""
=== Backtest Results ===
Strategy: {self.strategy_name}
Symbol: {self.symbol}
Period: {self.start_date} to {self.end_date}

Performance:
  Initial Capital: ${self.initial_capital:,.2f}
  Final Capital: ${self.final_capital:,.2f}
  Total Return: ${self.total_return:,.2f} ({self.total_return_pct:+.2f}%)

Trading Statistics:
  Total Trades: {self.total_trades}
  Winning Trades: {self.winning_trades}
  Losing Trades: {self.losing_trades}
  Win Rate: {self.win_rate:.2f}%

Risk Metrics:
  Max Drawdown: {self.max_drawdown:.2f}%
  Sharpe Ratio: {self.sharpe_ratio:.2f}
"""


class Backtester:
    """Backtesting engine for strategy evaluation."""

    def __init__(self, initial_capital: float = 10000, commission: float = 0.001):
        """Initialize backtester.

        Args:
            initial_capital: Starting capital
            commission: Commission rate (0.001 = 0.1%)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.capital = initial_capital
        self.position = None
        self.trades = []
        self.equity_curve = []

    def run_backtest(
        self,
        strategy: Strategy,
        historical_data: List[Dict],
        symbol: str = "UNKNOWN"
    ) -> BacktestResult:
        """Run backtest on historical data.

        Args:
            strategy: Strategy to test
            historical_data: List of OHLCV dictionaries
            symbol: Symbol being traded

        Returns:
            BacktestResult object
        """
        logger.info(f"Running backtest for {strategy.name} on {symbol}")

        # Reset state
        self.capital = self.initial_capital
        self.position = None
        self.trades = []
        self.equity_curve = []

        # Iterate through historical data
        for i in range(len(historical_data)):
            current_data = historical_data[:i+1]

            # Skip if not enough data for strategy
            if len(current_data) < 50:
                continue

            # Get signal from strategy
            signal = strategy.analyze(current_data)

            if signal is None:
                continue

            current_price = current_data[-1]['close']
            current_time = current_data[-1]['timestamp']

            # Execute trades based on signal
            if signal.signal_type == 'buy' and self.position is None:
                self._open_position(current_time, current_price, 'long', signal)
            elif signal.signal_type == 'sell' and self.position is not None:
                self._close_position(current_time, current_price)

            # Track equity
            current_equity = self._calculate_current_equity(current_price)
            self.equity_curve.append({
                'timestamp': current_time,
                'equity': current_equity,
                'price': current_price
            })

        # Close any open position at the end
        if self.position is not None:
            final_price = historical_data[-1]['close']
            final_time = historical_data[-1]['timestamp']
            self._close_position(final_time, final_price)

        # Calculate statistics
        return self._generate_results(
            strategy.name,
            symbol,
            historical_data[0]['timestamp'],
            historical_data[-1]['timestamp']
        )

    def _open_position(self, time: int, price: float, position_type: str, signal: Signal):
        """Open a new position.

        Args:
            time: Timestamp
            price: Entry price
            position_type: 'long' or 'short'
            signal: Signal that triggered the trade
        """
        # Calculate position size (use all capital)
        size = (self.capital * (1 - self.commission)) / price

        self.position = Trade(
            entry_time=time,
            entry_price=price,
            position_type=position_type,
            size=size,
            signal=signal
        )

        logger.debug(f"Opened {position_type} position: {size:.4f} units @ ${price:.2f}")

    def _close_position(self, time: int, price: float):
        """Close current position.

        Args:
            time: Timestamp
            price: Exit price
        """
        if self.position is None:
            return

        # Calculate P&L
        self.position.exit_time = time
        self.position.exit_price = price

        if self.position.position_type == 'long':
            self.position.profit_loss = (price - self.position.entry_price) * self.position.size
        else:  # short
            self.position.profit_loss = (self.position.entry_price - price) * self.position.size

        # Apply commission
        self.position.profit_loss -= (self.position.entry_price * self.position.size * self.commission)
        self.position.profit_loss -= (price * self.position.size * self.commission)

        # Calculate percentage
        self.position.profit_loss_pct = (self.position.profit_loss / self.capital) * 100

        # Update capital
        self.capital += self.position.profit_loss

        # Store trade
        self.trades.append(self.position)

        logger.debug(
            f"Closed {self.position.position_type} position @ ${price:.2f}, "
            f"P&L: ${self.position.profit_loss:.2f} ({self.position.profit_loss_pct:+.2f}%)"
        )

        self.position = None

    def _calculate_current_equity(self, current_price: float) -> float:
        """Calculate current total equity.

        Args:
            current_price: Current market price

        Returns:
            Total equity value
        """
        if self.position is None:
            return self.capital

        # Calculate unrealized P&L
        if self.position.position_type == 'long':
            unrealized_pl = (current_price - self.position.entry_price) * self.position.size
        else:
            unrealized_pl = (self.position.entry_price - current_price) * self.position.size

        return self.capital + unrealized_pl

    def _generate_results(
        self,
        strategy_name: str,
        symbol: str,
        start_time: int,
        end_time: int
    ) -> BacktestResult:
        """Generate backtest results.

        Args:
            strategy_name: Name of strategy
            symbol: Trading symbol
            start_time: Start timestamp
            end_time: End timestamp

        Returns:
            BacktestResult object
        """
        final_capital = self.capital
        total_return = final_capital - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100

        winning_trades = [t for t in self.trades if t.profit_loss > 0]
        losing_trades = [t for t in self.trades if t.profit_loss < 0]

        win_rate = (len(winning_trades) / len(self.trades) * 100) if self.trades else 0

        max_drawdown = self._calculate_max_drawdown()
        sharpe_ratio = self._calculate_sharpe_ratio()

        start_date = datetime.fromtimestamp(start_time / 1000).strftime('%Y-%m-%d')
        end_date = datetime.fromtimestamp(end_time / 1000).strftime('%Y-%m-%d')

        return BacktestResult(
            strategy_name=strategy_name,
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            initial_capital=self.initial_capital,
            final_capital=final_capital,
            total_return=total_return,
            total_return_pct=total_return_pct,
            total_trades=len(self.trades),
            winning_trades=len(winning_trades),
            losing_trades=len(losing_trades),
            win_rate=win_rate,
            max_drawdown=max_drawdown,
            sharpe_ratio=sharpe_ratio,
            trades=self.trades
        )

    def _calculate_max_drawdown(self) -> float:
        """Calculate maximum drawdown percentage.

        Returns:
            Max drawdown percentage
        """
        if not self.equity_curve:
            return 0.0

        peak = self.equity_curve[0]['equity']
        max_dd = 0.0

        for point in self.equity_curve:
            equity = point['equity']
            if equity > peak:
                peak = equity

            drawdown = ((peak - equity) / peak) * 100
            if drawdown > max_dd:
                max_dd = drawdown

        return max_dd

    def _calculate_sharpe_ratio(self, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio.

        Args:
            risk_free_rate: Annual risk-free rate

        Returns:
            Sharpe ratio
        """
        if len(self.equity_curve) < 2:
            return 0.0

        # Calculate daily returns
        returns = []
        for i in range(1, len(self.equity_curve)):
            prev_equity = self.equity_curve[i-1]['equity']
            curr_equity = self.equity_curve[i]['equity']
            daily_return = (curr_equity - prev_equity) / prev_equity
            returns.append(daily_return)

        if not returns:
            return 0.0

        # Calculate average return and standard deviation
        avg_return = sum(returns) / len(returns)
        variance = sum((r - avg_return) ** 2 for r in returns) / len(returns)
        std_dev = variance ** 0.5

        if std_dev == 0:
            return 0.0

        # Annualize (assuming daily data)
        daily_rf_rate = risk_free_rate / 365
        sharpe = (avg_return - daily_rf_rate) / std_dev * (365 ** 0.5)

        return sharpe


def run_strategy_backtest(
    strategy: Strategy,
    data_fetcher,
    symbol: str,
    timeframe: str = '1d',
    limit: int = 365,
    initial_capital: float = 10000
) -> BacktestResult:
    """Convenience function to run a backtest.

    Args:
        strategy: Strategy to test
        data_fetcher: Data fetcher instance
        symbol: Trading symbol
        timeframe: Data timeframe
        limit: Number of data points
        initial_capital: Starting capital

    Returns:
        BacktestResult object
    """
    logger.info(f"Fetching historical data for {symbol}...")
    historical_data = data_fetcher.get_historical_data(symbol, timeframe, limit)

    if not historical_data:
        raise ValueError(f"No historical data available for {symbol}")

    logger.info(f"Loaded {len(historical_data)} data points")

    backtester = Backtester(initial_capital=initial_capital)
    result = backtester.run_backtest(strategy, historical_data, symbol)

    return result
