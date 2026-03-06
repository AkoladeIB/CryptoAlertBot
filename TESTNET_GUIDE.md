# Binance Testnet Guide

This guide shows you how to use Binance Spot and Futures Testnet for testing the alert bot without risking real money.

## Why Use Testnet?

- **Risk-free testing** - Test strategies without real money
- **Unlimited testing** - Test alerts and strategies as much as you want
- **Real-time data** - Uses real market data for testing
- **Free API access** - No trading fees

## Binance Spot Testnet

### 1. Get Testnet API Keys

1. Visit [Binance Spot Testnet](https://testnet.binance.vision/)
2. Click "Generate HMAC_SHA256 Key" or log in with GitHub
3. Save your API Key and Secret Key

### 2. Get Testnet Funds

1. Log in to [Binance Spot Testnet](https://testnet.binance.vision/)
2. Click on your wallet
3. Click "Get Test Funds" to receive free testnet tokens (BTC, ETH, USDT, etc.)

### 3. Configure the Bot

Edit `config.yaml`:

```yaml
binance:
  api_key: "YOUR_TESTNET_API_KEY"
  api_secret: "YOUR_TESTNET_SECRET_KEY"
  testnet: true
  market_type: "spot"
```

## Binance Futures Testnet

### 1. Get Testnet API Keys

1. Visit [Binance Futures Testnet](https://testnet.binancefuture.com/)
2. Log in with your Binance account or create a testnet account
3. Go to API Management
4. Create new API key
5. Save your API Key and Secret Key

### 2. Get Testnet Funds

1. Log in to [Binance Futures Testnet](https://testnet.binancefuture.com/)
2. Navigate to your wallet
3. Request test USDT (usually you get 1000-10000 USDT)

### 3. Configure the Bot

Edit `config.yaml`:

```yaml
binance:
  api_key: "YOUR_FUTURES_TESTNET_API_KEY"
  api_secret: "YOUR_FUTURES_TESTNET_SECRET_KEY"
  testnet: true
  market_type: "futures"
```

## Configuration Options

### Testnet Mode

```yaml
binance:
  testnet: true   # Use testnet
  testnet: false  # Use production (REAL MONEY!)
```

### Market Type

```yaml
binance:
  market_type: "spot"     # Binance Spot market
  market_type: "futures"  # Binance Futures market
```

## Example Configurations

### Spot Testnet
```yaml
binance:
  api_key: "abc123..."
  api_secret: "xyz789..."
  testnet: true
  market_type: "spot"
```

### Futures Testnet
```yaml
binance:
  api_key: "def456..."
  api_secret: "uvw012..."
  testnet: true
  market_type: "futures"
```

### Spot Production (Real Money)
```yaml
binance:
  api_key: "your_real_api_key"
  api_secret: "your_real_api_secret"
  testnet: false
  market_type: "spot"
```

### Futures Production (Real Money)
```yaml
binance:
  api_key: "your_real_api_key"
  api_secret: "your_real_api_secret"
  testnet: false
  market_type: "futures"
```

## Alert Rules for Testnet

The alert rules work the same way on testnet. Example:

```yaml
alert_rules:
  - name: "BTC Testnet Alert"
    type: "price_threshold"
    symbol: "BTCUSDT"
    source: "binance"
    condition: "above"
    threshold: 50000
    enabled: true
```

## Important Notes

### Spot vs Futures Symbols

- **Spot**: BTCUSDT, ETHUSDT, BNBUSDT, etc.
- **Futures**: BTCUSDT, ETHUSDT (same symbols, but different markets)

### Testnet Limitations

1. **Testnet data is real** - Prices match production
2. **Orders are simulated** - No real money involved
3. **Testnet may reset** - Balances might be reset periodically
4. **Rate limits apply** - Similar to production API limits

### API Permissions

For the alert bot (read-only monitoring), you only need:
- ✅ **Enable Reading** - To fetch prices and data
- ❌ **Enable Trading** - NOT required (we're only monitoring)
- ❌ **Enable Withdrawals** - NOT required

## Testing Your Setup

### 1. Test Configuration
```bash
python bot.py check
```

This runs a single check to verify your API connection.

### 2. Test Notifications
```bash
python bot.py test
```

This sends test notifications to all enabled channels.

### 3. Start the Bot
```bash
python bot.py
```

## Switching Between Testnet and Production

### ⚠️ WARNING ⚠️

**ALWAYS double-check your configuration before running!**

To switch from testnet to production:

1. Change `testnet: true` to `testnet: false`
2. Update API keys to production keys
3. Verify the configuration
4. **Start with small thresholds to test**

## Testnet URLs

The bot automatically uses these URLs:

- **Spot Testnet**: `https://testnet.binance.vision`
- **Futures Testnet**: `https://testnet.binancefuture.com`
- **Spot Production**: `https://api.binance.com`
- **Futures Production**: `https://fapi.binance.com`

## Troubleshooting

### Error: "Invalid API key"
- Verify you're using testnet keys with `testnet: true`
- Verify you're using production keys with `testnet: false`
- Check that your API key is copied correctly

### Error: "Timestamp for this request"
- Your system clock may be out of sync
- Run: `sudo ntpdate -s time.nist.gov` (Linux/Mac)

### No data returned
- Verify the symbol exists on the market type (spot vs futures)
- Check testnet is online (testnets occasionally go down for maintenance)

### Connection refused
- Check your internet connection
- Verify testnet URLs are accessible
- Check firewall settings

## Best Practices

1. **Always test on testnet first** - Especially new strategies
2. **Use realistic amounts** - Testnet balances should simulate your real trading size
3. **Test all alert types** - Price, percentage, strategy signals
4. **Monitor logs** - Check `logs/alert_bot.log` for errors
5. **Start small on production** - When moving to production, start with conservative thresholds

## Resources

- [Binance Spot Testnet](https://testnet.binance.vision/)
- [Binance Futures Testnet](https://testnet.binancefuture.com/)
- [Binance API Documentation](https://binance-docs.github.io/apidocs/)
- [python-binance Documentation](https://python-binance.readthedocs.io/)

## Support

If you encounter issues:
1. Check the logs: `tail -f logs/alert_bot.log`
2. Verify your configuration
3. Test API connection manually
4. Check Binance testnet status

---

**Remember**: Testnet is for testing only. Always validate your strategies thoroughly before using real money!
