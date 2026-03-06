# Crypto/Stock Alert Bot 🚀

A professional, fully-featured alert bot that monitors cryptocurrency and stock markets and sends real-time notifications through multiple channels including Telegram, Discord, Email, and SMS.

## Features ✨

### Core Functionality
- **Real-time Market Monitoring** - Track cryptocurrency (via Binance) and stocks (via Yahoo Finance)
- **Multiple Alert Types**
  - Price threshold alerts (e.g., "BTC crossed $70,000")
  - Percentage change alerts (e.g., "ETH dropped 5% in 1 hour")
  - Strategy signal alerts (RSI, Moving Averages, etc.)
- **Multi-channel Notifications**
  - 📱 Telegram
  - 💬 Discord
  - 📧 Email
  - 📲 SMS (via Twilio)

### Advanced Features
- **Custom Alert Rules** - Define your own price and percentage-based alerts
- **Trading Strategy Signals** - Built-in technical indicators
  - RSI (Relative Strength Index)
  - Moving Average Crossovers
  - Bollinger Bands
  - MACD
- **Backtesting Engine** - Test strategies on historical data
  - Performance metrics (returns, win rate, Sharpe ratio)
  - Risk analysis (max drawdown)
  - Trade history

## Tech Stack 🛠️

- **Python 3.8+**
- **Data Sources**: Binance API, Yahoo Finance
- **Scheduler**: APScheduler
- **Notifications**: Telegram Bot API, Discord Webhooks, SMTP, Twilio
- **Analysis**: Custom technical indicators

## Installation 📦

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/crypto-alert-bot.git
cd crypto-alert-bot
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure the bot
```bash
cp config.yaml.example config.yaml
```

Edit `config.yaml` with your API keys and alert rules.

## Configuration ⚙️

### API Keys

#### Binance (for crypto data)
1. Create account at [Binance](https://www.binance.com)
2. Generate API key at Account > API Management
3. Add to `config.yaml`:
```yaml
binance:
  api_key: "YOUR_API_KEY"
  api_secret: "YOUR_API_SECRET"
```

#### Telegram
1. Create bot with [@BotFather](https://t.me/botfather)
2. Get bot token
3. Get your chat ID from [@userinfobot](https://t.me/userinfobot)
4. Add to `config.yaml`:
```yaml
notifications:
  telegram:
    enabled: true
    bot_token: "YOUR_BOT_TOKEN"
    chat_id: "YOUR_CHAT_ID"
```

#### Discord
1. Create webhook in Discord server settings
2. Copy webhook URL
3. Add to `config.yaml`:
```yaml
notifications:
  discord:
    enabled: true
    webhook_url: "YOUR_WEBHOOK_URL"
```

#### Email (Gmail example)
1. Enable 2-factor authentication
2. Generate app password
3. Add to `config.yaml`:
```yaml
notifications:
  email:
    enabled: true
    smtp_server: "smtp.gmail.com"
    smtp_port: 587
    sender_email: "your_email@gmail.com"
    sender_password: "your_app_password"
    recipient_emails:
      - "recipient@example.com"
```

#### SMS (Twilio)
1. Sign up at [Twilio](https://www.twilio.com)
2. Get Account SID and Auth Token
3. Get a phone number
4. Add to `config.yaml`:
```yaml
notifications:
  sms:
    enabled: true
    twilio_account_sid: "YOUR_ACCOUNT_SID"
    twilio_auth_token: "YOUR_AUTH_TOKEN"
    twilio_phone_number: "+1234567890"
    recipient_phone_numbers:
      - "+0987654321"
```

### Alert Rules

Configure custom alert rules in `config.yaml`:

```yaml
alert_rules:
  # Price threshold
  - name: "BTC Price Alert"
    type: "price_threshold"
    symbol: "BTCUSDT"
    source: "binance"
    condition: "above"  # or "below"
    threshold: 70000
    enabled: true

  # Percentage change
  - name: "ETH 5% Drop"
    type: "percentage_change"
    symbol: "ETHUSDT"
    source: "binance"
    timeframe: "1h"
    condition: "below"
    percentage: -5
    enabled: true

  # Strategy signal
  - name: "BTC RSI Oversold"
    type: "strategy_signal"
    symbol: "BTCUSDT"
    source: "binance"
    strategy: "rsi_oversold"
    parameters:
      period: 14
      threshold: 30
    enabled: true
```

## Usage 🚀

### Start the bot
```bash
python bot.py
```

The bot will run continuously and check alerts based on your configured interval (default: 60 seconds).

### Test notifications
```bash
python bot.py test
```

This sends a test message to all enabled notification channels.

### Run single check
```bash
python bot.py check
```

Runs one alert check cycle without starting the scheduler.

### Backtesting

Create a backtesting script:

```python
from data_fetchers import BinanceDataFetcher
from strategies import RSIStrategy
from backtesting import run_strategy_backtest

# Initialize data fetcher
fetcher = BinanceDataFetcher(api_key="YOUR_KEY", api_secret="YOUR_SECRET")

# Create strategy
strategy = RSIStrategy(period=14, oversold=30, overbought=70)

# Run backtest
result = run_strategy_backtest(
    strategy=strategy,
    data_fetcher=fetcher,
    symbol="BTCUSDT",
    timeframe="1h",
    limit=1000,
    initial_capital=10000
)

print(result)
```

## Project Structure 📁

```
crypto-alert-bot/
├── bot.py                  # Main application
├── config.yaml.example     # Example configuration
├── config_loader.py        # Configuration management
├── data_fetchers.py        # Market data fetchers
├── alert_engine.py         # Alert rule engine
├── notifiers.py           # Notification handlers
├── strategies.py          # Trading strategies
├── backtesting.py         # Backtesting engine
├── requirements.txt       # Dependencies
├── setup.py              # Package setup
├── .gitignore            # Git ignore rules
└── logs/                 # Log files
```

## Alert Types 📊

### 1. Price Threshold Alerts
Triggered when price crosses a specific level.

**Example**: Alert when BTC goes above $70,000

### 2. Percentage Change Alerts
Triggered when price changes by a certain percentage within a timeframe.

**Example**: Alert when ETH drops 5% in 1 hour

### 3. Strategy Signal Alerts
Triggered based on technical analysis indicators.

**Available Strategies**:
- **RSI Oversold/Overbought** - Relative Strength Index signals
- **MA Crossover** - Moving Average crossover signals
- **Bollinger Bands** - Price touching bands

## Technical Indicators 📈

Built-in indicators available for strategies:
- Simple Moving Average (SMA)
- Exponential Moving Average (EMA)
- Relative Strength Index (RSI)
- MACD (Moving Average Convergence Divergence)
- Bollinger Bands

## Backtesting Metrics 📉

The backtesting engine provides comprehensive metrics:
- **Returns**: Total and percentage returns
- **Win Rate**: Percentage of profitable trades
- **Sharpe Ratio**: Risk-adjusted returns
- **Max Drawdown**: Largest peak-to-trough decline
- **Trade History**: Detailed record of all trades

## Example Alerts 💬

### Price Alert
```
🚨 BTC Price Alert
Symbol: BTCUSDT
Current Price: $70,500.00
Condition: ABOVE $70,000.00
Time: 2024-01-15 14:30:00
```

### Percentage Change Alert
```
📉 ETH 5% Drop
Symbol: ETHUSDT
Change: -5.23% in 1h
Previous: $3,200.00
Current: $3,032.64
Time: 2024-01-15 14:30:00
```

### Strategy Signal Alert
```
💡 BTC RSI Oversold
Symbol: BTCUSDT
Signal: RSI Oversold (< 30)
Value: 28.45
Time: 2024-01-15 14:30:00
```

## Scheduling ⏰

The bot uses APScheduler to run periodic checks. Configure the interval in `config.yaml`:

```yaml
scheduler:
  check_interval: 60  # seconds
  timezone: "UTC"
```

## Logging 📝

Logs are stored in `logs/alert_bot.log` and also printed to console.

Configure log level in `config.yaml`:
```yaml
logging:
  level: "INFO"  # DEBUG, INFO, WARNING, ERROR
  file: "logs/alert_bot.log"
```

## Development 🔧

### Run tests
```bash
pytest tests/
```

### Code formatting
```bash
black .
```

### Linting
```bash
flake8 .
```

## Best Practices 💡

1. **Start with test mode** - Use `python bot.py test` to verify notifications work
2. **Use conservative thresholds** - Avoid too many alerts
3. **Monitor logs** - Check `logs/alert_bot.log` regularly
4. **Secure your keys** - Never commit `config.yaml` to version control
5. **Test strategies** - Use backtesting before relying on signals

## Troubleshooting 🔍

### No notifications received
- Check API keys are correct
- Verify notification channels are enabled in config
- Check logs for error messages

### Data fetching errors
- Verify Binance API keys
- Check internet connection
- Review rate limits

### Bot stops unexpectedly
- Check logs for errors
- Ensure sufficient system resources
- Verify all dependencies installed

## Contributing 🤝

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License 📄

MIT License - feel free to use and modify for your needs.

## Disclaimer ⚠️

This bot is for informational purposes only. Not financial advice. Use at your own risk. Always do your own research before making investment decisions.

## Support 💬

For issues and questions:
- Open an issue on GitHub
- Check existing issues for solutions

## Roadmap 🗺️

Future enhancements:
- [ ] Web dashboard
- [ ] More technical indicators
- [ ] Portfolio tracking
- [ ] Price prediction models
- [ ] Webhook support
- [ ] Docker deployment

## Acknowledgments 🙏

- Binance API
- Yahoo Finance
- APScheduler
- Telegram Bot API
- All contributors

---Happy trading! 🚀
