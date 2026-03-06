# Data Sources Guide

The Alert Bot supports multiple data sources for monitoring cryptocurrencies, stocks, forex, and other financial instruments.

## Supported Data Sources

| Source | Type | Markets | Free Tier | Testnet |
|--------|------|---------|-----------|---------|
| **Binance** | Crypto | Spot, Futures | ✅ Yes | ✅ Yes |
| **Yahoo Finance** | Stocks | Stocks, ETFs, Indices | ✅ Yes | ❌ No |
| **OANDA** | Forex | Currency Pairs | ✅ Yes | ✅ Yes (Practice) |
| **TwelveData** | Multi-Asset | Stocks, Crypto, Forex | ✅ Limited | ❌ No |
| **Alpha Vantage** | Multi-Asset | Stocks, Crypto, Forex | ✅ Limited | ❌ No |

---

## 1. Binance (Crypto)

### Markets
- **Spot**: BTC, ETH, BNB, and 500+ cryptocurrencies
- **Futures**: Perpetual and quarterly futures contracts

### Configuration
```yaml
binance:
  api_key: "YOUR_API_KEY"
  api_secret: "YOUR_SECRET_KEY"
  testnet: true  # Use testnet for testing
  market_type: "spot"  # "spot" or "futures"
```

### Getting Started
1. Create account at [Binance](https://www.binance.com)
2. Generate API key in Account Settings → API Management
3. For testnet:
   - Spot: [testnet.binance.vision](https://testnet.binance.vision/)
   - Futures: [testnet.binancefuture.com](https://testnet.binancefuture.com/)

### Symbol Format
- Spot: `BTCUSDT`, `ETHUSDT`, `BNBUSDT`
- Futures: `BTCUSDT`, `ETHUSDT`

### Example Alert
```yaml
alert_rules:
  - name: "BTC Price Alert"
    type: "price_threshold"
    symbol: "BTCUSDT"
    source: "binance"
    condition: "above"
    threshold: 70000
    enabled: true
```

### Rate Limits
- **Free tier**: 1200 requests/minute
- **With API key**: Higher limits based on account level

### Pros & Cons
✅ Real-time data
✅ No API costs
✅ Testnet available
✅ High rate limits
❌ Crypto only

---

## 2. Yahoo Finance (Stocks)

### Markets
- US & International stocks
- ETFs
- Indices (S&P 500, NASDAQ, etc.)
- Commodities

### Configuration
```yaml
# No API key required!
```

### Getting Started
No registration needed - works out of the box!

### Symbol Format
- US Stocks: `AAPL`, `TSLA`, `GOOGL`
- International: `TSLA.L` (London), `AAPL.SW` (Swiss)
- Indices: `^GSPC` (S&P 500), `^IXIC` (NASDAQ)

### Example Alert
```yaml
alert_rules:
  - name: "Apple Stock Alert"
    type: "price_threshold"
    symbol: "AAPL"
    source: "yahoo"
    condition: "below"
    threshold: 150
    enabled: true
```

### Rate Limits
- Unofficial API - use responsibly
- Recommended: Check every 60+ seconds

### Pros & Cons
✅ Free, no API key
✅ Wide coverage
✅ Easy to use
❌ Unofficial API
❌ Limited intraday data
❌ No crypto support

---

## 3. OANDA (Forex)

### Markets
- 70+ currency pairs
- Metals (Gold, Silver)
- Commodities (Oil)
- Indices

### Configuration
```yaml
oanda:
  api_key: "YOUR_OANDA_API_KEY"
  account_type: "practice"  # "practice" or "live"
```

### Getting Started
1. Sign up at [OANDA](https://www.oanda.com)
2. Get API key from Account → Manage API Access
3. Practice account for testing (free virtual money)

### Symbol Format
- Currency pairs: `EUR_USD`, `GBP_USD`, `USD_JPY`
- Metals: `XAU_USD` (Gold), `XAG_USD` (Silver)
- Oil: `BCO_USD` (Brent), `WTICO_USD` (WTI)

### Example Alert
```yaml
alert_rules:
  - name: "EUR/USD Alert"
    type: "price_threshold"
    symbol: "EUR_USD"
    source: "oanda"
    condition: "above"
    threshold: 1.10
    enabled: true
```

### Rate Limits
- **Practice**: Generous limits
- **Live**: Based on account type

### Pros & Cons
✅ Professional forex data
✅ Practice account available
✅ Real-time prices
✅ Good documentation
❌ Requires registration
❌ Primarily forex

---

## 4. TwelveData (Multi-Asset)

### Markets
- 5000+ Stocks (US & International)
- 1000+ Cryptocurrencies
- 150+ Forex pairs
- ETFs, Indices, Commodities

### Configuration
```yaml
twelvedata:
  api_key: "YOUR_TWELVEDATA_API_KEY"
```

### Getting Started
1. Sign up at [TwelveData](https://twelvedata.com)
2. Get free API key from dashboard
3. Free tier: 800 API credits/day

### Symbol Format
- Stocks: `AAPL`, `TSLA`, `MSFT`
- Crypto: `BTC/USD`, `ETH/USD`
- Forex: `EUR/USD`, `GBP/USD`

### Example Alert
```yaml
alert_rules:
  - name: "Tesla Alert"
    type: "price_threshold"
    symbol: "TSLA"
    source: "twelvedata"
    condition: "below"
    threshold: 200
    enabled: true
```

### Rate Limits
- **Free tier**: 800 API credits/day (~55 symbols daily)
- **Paid tiers**: Higher limits

### Pros & Cons
✅ Multi-asset coverage
✅ Good documentation
✅ Clean API
✅ Reasonable free tier
❌ Limited free tier
❌ Requires API key

---

## 5. Alpha Vantage (Multi-Asset)

### Markets
- Stocks (US & Global)
- Cryptocurrencies
- Forex
- Commodities

### Configuration
```yaml
alphavantage:
  api_key: "YOUR_ALPHAVANTAGE_API_KEY"
```

### Getting Started
1. Get free API key at [Alpha Vantage](https://www.alphavantage.co/support/#api-key)
2. No credit card required
3. Free tier: 25 requests/day

### Symbol Format
- Stocks: `AAPL`, `IBM`, `GOOGL`
- Crypto: `BTC`, `ETH`
- Forex: Standard pairs

### Example Alert
```yaml
alert_rules:
  - name: "Google Stock Alert"
    type: "percentage_change"
    symbol: "GOOGL"
    source: "alphavantage"
    timeframe: "1d"
    condition: "above"
    percentage: 2
    enabled: true
```

### Rate Limits
- **Free tier**: 25 requests/day, 5 requests/minute
- **Paid tiers**: Higher limits

### Pros & Cons
✅ Free API key
✅ Multiple asset classes
✅ Good for daily data
❌ Very limited free tier
❌ Slow rate limits

---

## Comparison Matrix

### Best For...

| Use Case | Recommended Source |
|----------|-------------------|
| **Crypto (Real-time)** | Binance |
| **US Stocks** | Yahoo Finance or TwelveData |
| **Forex Trading** | OANDA |
| **Multi-Asset Portfolio** | TwelveData |
| **Testing/Development** | Binance Testnet or OANDA Practice |
| **No API Key Required** | Yahoo Finance |
| **Daily Stock Data** | Alpha Vantage or Yahoo |

### Cost Comparison

| Source | Free Tier | Cost |
|--------|-----------|------|
| **Binance** | Unlimited | Free |
| **Yahoo Finance** | Unlimited | Free |
| **OANDA** | Practice account | Free (Practice) |
| **TwelveData** | 800 credits/day | $0-$79/month |
| **Alpha Vantage** | 25 requests/day | $0-$50/month |

---

## Mixing Data Sources

You can use multiple data sources in one configuration:

```yaml
alert_rules:
  # Crypto from Binance
  - name: "BTC Alert"
    symbol: "BTCUSDT"
    source: "binance"
    ...

  # Stocks from Yahoo
  - name: "Apple Alert"
    symbol: "AAPL"
    source: "yahoo"
    ...

  # Forex from OANDA
  - name: "EUR/USD Alert"
    symbol: "EUR_USD"
    source: "oanda"
    ...
```

---

## Symbol Format Reference

### Binance
```
BTCUSDT   - Bitcoin/USDT
ETHBTC    - Ethereum/Bitcoin
BNBUSDT   - Binance Coin/USDT
```

### Yahoo Finance
```
AAPL      - Apple Inc.
TSLA      - Tesla
^GSPC     - S&P 500 Index
BTC-USD   - Bitcoin (limited support)
```

### OANDA
```
EUR_USD   - Euro/US Dollar
GBP_JPY   - British Pound/Japanese Yen
XAU_USD   - Gold/US Dollar
```

### TwelveData
```
AAPL      - Apple stock
BTC/USD   - Bitcoin/USD
EUR/USD   - Euro/USD forex
```

### Alpha Vantage
```
AAPL      - Apple stock
IBM       - IBM stock
MSFT      - Microsoft stock
```

---

## Timeframes Support

| Source | 1m | 5m | 15m | 1h | 4h | 1d |
|--------|----|----|-----|----|----|-----|
| Binance | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Yahoo | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ |
| OANDA | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| TwelveData | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Alpha Vantage | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |

---

## Adding Custom Data Sources

The bot is extensible! To add your own data source:

1. Create a new class inheriting from `DataFetcher`:

```python
class MyCustomDataFetcher(DataFetcher):
    def __init__(self, api_key: str):
        self.api_key = api_key

    def get_current_price(self, symbol: str) -> Optional[float]:
        # Your implementation
        pass

    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[Dict]:
        # Your implementation
        pass
```

2. Register in `DataFetcherFactory`:

```python
elif source == 'mycustom':
    config = config.get('mycustom', {})
    return MyCustomDataFetcher(config.get('api_key'))
```

3. Add to configuration:

```yaml
mycustom:
  api_key: "YOUR_API_KEY"
```

---

## Troubleshooting

### "Invalid API key" Error
- Verify API key is correct
- Check if API key has required permissions
- For testnet, ensure using testnet keys

### "Symbol not found" Error
- Verify symbol format for the specific source
- Check if symbol exists on that exchange/service
- Case sensitivity matters for some sources

### Rate Limit Errors
- Increase `check_interval` in config
- Reduce number of active alerts
- Upgrade to paid tier if needed
- Use caching (built-in)

### No Data Returned
- Check internet connection
- Verify API service is online
- Review logs for specific errors
- Test with known working symbols

---

## Best Practices

1. **Start with free tiers** - Test before upgrading
2. **Use testnet** - For crypto, always test on testnet first
3. **Respect rate limits** - Set appropriate check intervals
4. **Monitor costs** - Track API usage on paid tiers
5. **Mix sources** - Use best source for each asset type
6. **Cache wisely** - Built-in caching helps reduce API calls
7. **Log everything** - Check logs to optimize usage

---

## Resources

- [Binance API Docs](https://binance-docs.github.io/apidocs/)
- [OANDA API Docs](https://developer.oanda.com/)
- [TwelveData API Docs](https://twelvedata.com/docs)
- [Alpha Vantage API Docs](https://www.alphavantage.co/documentation/)
- [yfinance Docs](https://pypi.org/project/yfinance/)

---

**Need help?** Check the logs at `logs/alert_bot.log` for detailed error messages.
