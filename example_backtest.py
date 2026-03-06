"""Example backtesting script."""
from config_loader import Config
from data_fetchers import DataFetcherFactory
from strategies import RSIStrategy, MACrossoverStrategy, BollingerBandsStrategy
from backtesting import run_strategy_backtest
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Run backtesting examples."""
    # Load configuration
    config = Config()

    # Initialize data fetcher
    binance_fetcher = DataFetcherFactory.create_fetcher('binance', config.config)

    # Define parameters
    symbol = "BTCUSDT"
    timeframe = "1d"
    limit = 365  # 1 year of daily data
    initial_capital = 10000

    print("=" * 60)
    print("BACKTESTING TRADING STRATEGIES")
    print("=" * 60)
    print(f"\nSymbol: {symbol}")
    print(f"Timeframe: {timeframe}")
    print(f"Period: {limit} candles")
    print(f"Initial Capital: ${initial_capital:,.2f}")
    print("\n" + "=" * 60)

    # Test 1: RSI Strategy
    print("\n1. Testing RSI Strategy...")
    print("-" * 60)
    rsi_strategy = RSIStrategy(period=14, oversold=30, overbought=70)

    try:
        rsi_result = run_strategy_backtest(
            strategy=rsi_strategy,
            data_fetcher=binance_fetcher,
            symbol=symbol,
            timeframe=timeframe,
            limit=limit,
            initial_capital=initial_capital
        )
        print(rsi_result)
    except Exception as e:
        logger.error(f"Error running RSI backtest: {e}")

    # Test 2: MA Crossover Strategy
    print("\n2. Testing MA Crossover Strategy...")
    print("-" * 60)
    ma_strategy = MACrossoverStrategy(fast_period=50, slow_period=200)

    try:
        ma_result = run_strategy_backtest(
            strategy=ma_strategy,
            data_fetcher=binance_fetcher,
            symbol=symbol,
            timeframe=timeframe,
            limit=limit,
            initial_capital=initial_capital
        )
        print(ma_result)
    except Exception as e:
        logger.error(f"Error running MA backtest: {e}")

    # Test 3: Bollinger Bands Strategy
    print("\n3. Testing Bollinger Bands Strategy...")
    print("-" * 60)
    bb_strategy = BollingerBandsStrategy(period=20, std_dev=2.0)

    try:
        bb_result = run_strategy_backtest(
            strategy=bb_strategy,
            data_fetcher=binance_fetcher,
            symbol=symbol,
            timeframe=timeframe,
            limit=limit,
            initial_capital=initial_capital
        )
        print(bb_result)
    except Exception as e:
        logger.error(f"Error running Bollinger Bands backtest: {e}")

    print("\n" + "=" * 60)
    print("BACKTESTING COMPLETED")
    print("=" * 60)


if __name__ == '__main__':
    main()
