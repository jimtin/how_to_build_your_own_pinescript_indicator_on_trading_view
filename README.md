# How to Build Your Own TradingView Indicators in PineScript

How do you catch a moving average crossover without watching your chart all day?

In this TradeOxy series for beginners, we’ll build a TradingView indicator with two moving averages in Pine Script v6. We’ll send crossover alerts to Python, then use Rust to check that incoming alerts carry a shared secret.

## Episode 1 · Build your first SMA indicator

Plot two simple moving averages (SMAs) on your chart. The orange line averages the last 9 closing prices and the blue line averages the last 25. Change either length and see where the lines cross.

[Read Episode 1 on Medium](https://appnologyjames.medium.com/build-your-first-tradingview-indicator-pinescript-for-beginners-b40137a908db) · [Get the Pine Script](./Ep1%3AFirst_Indicator/my-first-sma-indicator.pine) · [Setup and snippets](./Ep1%3AFirst_Indicator/)

## Episode 2 · Mark the crossover on your chart

A green arrow marks where the orange line crosses above the blue one. A red arrow marks the opposite move. The indicator waits for the candle to close, so you can see which crosses held.

[Read Episode 2 on Medium](https://appnologyjames.medium.com/make-your-tradingview-chart-more-useful-visuals-with-pine-script-226b5da3b0c1) · [Get the Pine Script](./Ep2%3ACrossover_Arrows/sma-crossover-arrows.pine) · [Arrow settings](./Ep2%3ACrossover_Arrows/)

## Episode 3 · Get a TradingView alert

Let TradingView watch for the same crossover that draws the arrow. Use `alertcondition()` to choose which direction triggers a notification, or `alert()` to send both directions as JSON for Episode 4.

[Read Episode 3 on Medium](https://appnologyjames.medium.com/never-miss-a-signal-build-your-own-tradingview-alerts-with-pine-script-ce12d90c12b2) · [Simple alerts](./Ep3%3ASMA_Alerts/sma-alertcondition.pine) · [JSON alerts](./Ep3%3ASMA_Alerts/sma-alert-json.pine) · [Alert setup](./Ep3%3ASMA_Alerts/)

## Episode 4 · Send TradingView alerts to Python

Send a test alert to a Python webhook receiver on your computer. Once you see the message below in your terminal, connect TradingView through a Cloudflare tunnel to receive alerts from your own chart.

```text
Bullish alert for USDJPY at a price of 152.350 received
```

[Read Episode 4 on Medium](https://appnologyjames.medium.com/how-to-send-tradingview-alerts-anywhere-even-your-local-computer-with-webhooks-9329415e39b7) · [Get the Python receiver](./Ep4%3ATradingView_Webhooks/webhook_receiver.py) · [Test the webhook](./Ep4%3ATradingView_Webhooks/)

## Episode 5 · Advanced Webhooks, Part 1

Run one Python command to build and start a local Rust receiver. The tester times a valid alert, then checks that the receiver rejects missing or incorrect secrets and malformed JSON.

[Read Episode 5 on Medium](https://appnologyjames.medium.com/upgrade-your-trading-with-tradingview-and-ai-integration-advanced-webhooks-pt-1-a95c896d2c68) · [Run the example](./Ep5_Advanced_Webhooks_Pt_1/) · [Get the orchestrator](./Ep5_Advanced_Webhooks_Pt_1/orchestrator.py) · [Get the Rust receiver](./Ep5_Advanced_Webhooks_Pt_1/rust_receiver/src/main.rs)

© james16684
