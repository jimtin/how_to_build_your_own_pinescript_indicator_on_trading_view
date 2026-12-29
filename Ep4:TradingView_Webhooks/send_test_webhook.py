# How to Build Your Own TradingView Indicators in PineScript
# Episode 4 — "How To Send TradingView Alerts Anywhere (Even Your Local Computer) With Webhooks" by AppnologyJames
# Article URL: https://appnologyjames.medium.com/how-to-send-tradingview-alerts-anywhere-even-your-local-computer-with-webhooks-9329415e39b7
# Main GitHub repo: https://github.com/jimtin/how_to_build_your_own_pinescript_indicator_on_trading_view

import json
import urllib.request

# Define the webhook URL
webhook_url = "http://127.0.0.1:15000/webhook"

# Create a fake TradingView alert
alert = {
    "direction": "bullish",
    "symbol": "USDJPY",
    "timeframe": "15",
    "price": 152.350,
    "sma1": 152.285,
    "sma2": 152.270
}

# Convert the alert into JSON
data = json.dumps(alert).encode("utf-8")

# Create the webhook request
request = urllib.request.Request(
    url=webhook_url,
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST"
)

# Send the webhook and print the response
with urllib.request.urlopen(request, timeout=10) as response:
    print(response.status)
    print(response.read().decode("utf-8"))
