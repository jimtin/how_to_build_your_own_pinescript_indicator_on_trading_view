# Episode 3 · TradingView alerts in Pine Script

[Read the article on Medium](https://appnologyjames.medium.com/never-miss-a-signal-build-your-own-tradingview-alerts-with-pine-script-ce12d90c12b2)

Both scripts include the moving averages and arrows from Episode 2. Each uses the same confirmed crossover at candle close. Turning off **Show Crossovers** hides the arrows and leaves the alerts active.

## Which script should I use?

| I want to… | Complete script | Code snippet |
| --- | --- | --- |
| Get a notification for a direction I choose | [Simple alerts with `alertcondition()`](./sma-alertcondition.pine) | [Two alert conditions](https://gist.github.com/jimtin/bccae0915a7b7727e802f15ca7e4e90b) |
| Send both directions to Python in Episode 4 | [JSON alerts with `alert()`](./sma-alert-json.pine) | [Build the JSON message](https://gist.github.com/jimtin/7f1305874f3a577b8ef68431c11e52d4) |

## Create the alert

1. Paste **one** complete script into the Pine Editor, save it and add it to your chart.
2. Select **Alert** in the chart toolbar. If the suggestions menu opens, select **Create manually**.
3. Under **Condition**, select **My First SMA Indicator**.
4. Choose the option for your script below, set your notification preferences and click **Create**.

### Simple notifications

Choose **Bullish SMA Crossover** or **Bearish SMA Crossover** and set the trigger to **Once Per Bar Close**. To receive both, create a second alert for the other direction.

If you see **SMA 1**, **SMA 2** or **Bullish Crossover** alongside a **Crossing** menu, you’re looking at the plotted values. Look for the condition with **SMA** in the name, such as **Bullish SMA Crossover**.

### JSON for a webhook

Choose **Any alert() function call**. One alert covers both directions. If that option is missing, check that the [JSON script](./sma-alert-json.pine) is the version on your chart.

Here’s the sample message you’ll use to test the receiver in Episode 4.

```json
{
    "direction": "bullish",
    "symbol": "USDJPY",
    "timeframe": "15",
    "price": 152.350,
    "sma1": 152.285,
    "sma2": 152.270
}
```

## Pine Script reference

- [`alertcondition()`](https://www.tradingview.com/pine-script-reference/v6/#fun_alertcondition) and [`alert()`](https://www.tradingview.com/pine-script-reference/v6/#fun_alert)
- [`str.format()`](https://www.tradingview.com/pine-script-reference/v6/#fun_str.format) fills in the JSON message.
- [Pine Script alerts](https://www.tradingview.com/pine-script-docs/concepts/alerts/) and [troubleshooting alerts](https://www.tradingview.com/pine-script-docs/faq/alerts/)

[All episodes](../README.md) · [Next: Receive the alert in Python](../Ep4%3ATradingView_Webhooks/)
