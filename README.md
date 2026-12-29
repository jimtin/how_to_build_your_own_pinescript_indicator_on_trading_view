# How to Build Your Own TradingView Indicators in PineScript

## Episode 1 — Build your first TradingView indicator

[Read the tutorial on Medium by AppnologyJames](https://appnologyjames.medium.com/build-your-first-tradingview-indicator-pinescript-for-beginners-b40137a908db) · [Open the complete Pine Script v6 indicator](./Ep1:First_Indicator/my-first-sma-indicator.pine)

The indicator draws two simple moving averages of closing prices on the price chart. The orange line starts at 9 bars and the blue line at 25. You can adjust each length independently from 1 to 500 bars in **Settings → Inputs**.

To follow along, create a new indicator in TradingView’s Pine Editor, replace the starter code with the complete script, save it, and select **Add to chart**.

### Code snippets in article order

1. [Declare the Pine version and indicator](https://gist.github.com/jimtin/836eb317e4a8dfd79f45f9d872f50280)
2. [Define the two adjustable lengths](https://gist.github.com/jimtin/47c6bc199361b9e38b71112b6ebf8309)
3. [Calculate both moving averages](https://gist.github.com/jimtin/0139a55ea5aa227701207b8fbcfff831)
4. [Plot the orange and blue lines](https://gist.github.com/jimtin/8524f984edf82f4e25ac0782f873c770)

## Episode 2 — Make your TradingView chart (more) useful

[Read the tutorial on Medium by AppnologyJames](https://appnologyjames.medium.com/make-your-tradingview-chart-more-useful-visuals-with-pine-script-226b5da3b0c1) · [Open the complete Pine Script v6 indicator](./Ep2:Crossover_Arrows/sma-crossover-arrows.pine)

Building on the Episode 1 indicator, this episode adds arrows that mark every SMA cross. A green up arrow appears when the shorter SMA crosses above the longer one, and a red down arrow when it crosses below. Each signal waits for the candle to close before it shows.

Each arrow sits below the lowest (or above the highest) of the candle and the two SMA lines, spaced by the 14-bar Average True Range (ATR), so it stays clear of the price action at any zoom level. Two new settings in **Settings → Inputs** control them:

- **Arrow Spacing** (default 0.5, minimum 0.1): multiplies the ATR to set how far each arrow sits from the candle and lines.
- **Show Crossovers** (on by default): switches the arrows on or off.

To follow along, replace your Episode 1 script in the Pine Editor with the complete script above, save it, and the arrows appear on the chart.

### Further reading

- [`ta.crossover()`](https://www.tradingview.com/pine-script-reference/v6/#fun_ta.crossover) and [`ta.crossunder()`](https://www.tradingview.com/pine-script-reference/v6/#fun_ta.crossunder): detect the two kinds of cross
- [Bar states](https://www.tradingview.com/pine-script-docs/concepts/bar-states/) and [Repainting](https://www.tradingview.com/pine-script-docs/concepts/repainting/): why signals wait for the candle to close
- [`ta.atr()`](https://www.tradingview.com/pine-script-reference/v6/#fun_ta.atr): the Average True Range used to space the arrows
- [Text and shapes](https://www.tradingview.com/pine-script-docs/visuals/text-and-shapes/) and [`plotchar()`](https://www.tradingview.com/pine-script-reference/v6/#fun_plotchar): how the arrows are drawn
- [`input.float()`](https://www.tradingview.com/pine-script-reference/v6/#fun_input.float) and [`input.bool()`](https://www.tradingview.com/pine-script-reference/v6/#fun_input.bool): the two new settings

## Episode 3 — Never miss a signal: build your own TradingView alerts with Pine Script

[Read the tutorial on Medium by AppnologyJames](https://appnologyjames.medium.com/never-miss-a-signal-build-your-own-tradingview-alerts-with-pine-script-ce12d90c12b2)

Building on the Episode 2 indicator, this episode sends you an alert whenever the two SMAs cross. Each alert waits for the candle to close. Turning off **Show Crossovers** hides the arrows but leaves the alerts working.

There are two versions of the script. Choose the one that suits you:

| Complete Pine Script v6 indicator | Best for | What to select in TradingView | Code snippet |
| --- | --- | --- | --- |
| [Separate alerts with `alertcondition()`](./Ep3:SMA_Alerts/sma-alertcondition.pine) | Simple notifications | **Bullish SMA Crossover** or **Bearish SMA Crossover**. Create one alert per direction and choose **Once Per Bar Close**. | [Alert conditions](https://gist.github.com/jimtin/bccae0915a7b7727e802f15ca7e4e90b) |
| [JSON messages with `alert()`](./Ep3:SMA_Alerts/sma-alert-json.pine) | Sending alerts to other software | **Any alert() function call**. One alert covers both directions. | [JSON alert](https://gist.github.com/jimtin/7f1305874f3a577b8ef68431c11e52d4) |

To follow along:

1. Copy **one** complete script into the Pine Editor, save it, and select **Add to chart**.
2. Select **Alert** on the chart toolbar, then **Create manually**.
3. Under **Condition**, choose **My First SMA Indicator**, then the option from the table above.
4. Choose how you want to be notified and click **Create**.

The JSON version sends a message like this:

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

### Further reading

- [`alertcondition()`](https://www.tradingview.com/pine-script-reference/v6/#fun_alertcondition) and [`alert()`](https://www.tradingview.com/pine-script-reference/v6/#fun_alert): the two ways to create alerts
- [`str.format()`](https://www.tradingview.com/pine-script-reference/v6/#fun_str.format): fills in the JSON message
- [Pine Script alerts](https://www.tradingview.com/pine-script-docs/concepts/alerts/) and [Troubleshooting alerts](https://www.tradingview.com/pine-script-docs/faq/alerts/): how alerts work and what to check if one doesn't arrive

## Episode 4 — How to send TradingView alerts anywhere (even your local computer) with webhooks

[Read the tutorial on Medium by AppnologyJames](https://appnologyjames.medium.com/how-to-send-tradingview-alerts-anywhere-even-your-local-computer-with-webhooks-9329415e39b7) · [Open the four Python examples](./Ep4%3ATradingView_Webhooks/)

Use the [Episode 3 JSON indicator](./Ep3:SMA_Alerts/sma-alert-json.pine) to send a crossover alert to a Python script on your computer. The four examples use only the Python standard library. Start with a local test before connecting TradingView.

### Code in article order

| Step | Python file | What it does | Gist |
| --- | --- | --- | --- |
| 1.2 | [`send_test_webhook.py`](./Ep4%3ATradingView_Webhooks/send_test_webhook.py) | Sends one sample USDJPY alert to port 15000. | [First sender](https://gist.github.com/jimtin/a319e1dc05c91950967371095a60a134) |
| 1.2 | [`send_test_webhook_with_retries.py`](./Ep4%3ATradingView_Webhooks/send_test_webhook_with_retries.py) | Reports connection errors and tries up to three more ports after HTTP 403, 404 or 405. | [Retry sender](https://gist.github.com/jimtin/4a5f3b46658cbace48281cd9bad249f3) |
| 1.3 | [`webhook_receiver.py`](./Ep4%3ATradingView_Webhooks/webhook_receiver.py) | Receives JSON at `/webhook`, prints the alert and returns it to the sender. | [Receiver](https://gist.github.com/jimtin/52a3a7bb9d9447459fadc923ac30bf02) |
| 2.3 | [`send_test_webhook_with_cloudflare.py`](./Ep4%3ATradingView_Webhooks/send_test_webhook_with_cloudflare.py) | Accepts an HTTPS tunnel URL. Press Enter to keep testing locally. | [Tunnel sender](https://gist.github.com/jimtin/5292c2ff51b10978063f0958d1287be6) |

### Try it locally

Open two terminals in [the Episode 4 folder](./Ep4%3ATradingView_Webhooks/). In the first, run `python3 webhook_receiver.py`. In the second, run `python3 send_test_webhook_with_retries.py`. Both terminals should display the same message.

```text
Bullish alert for USDJPY at a price of 152.350 received
```

The receiver uses `127.0.0.1:15000`. A refused connection stops the sender. An HTTP error can mean another service answered, so use only the sample data when testing retries. If port 15000 is busy, free it before starting this receiver.

### Try a temporary tunnel

With the receiver running, start a [Cloudflare Quick Tunnel](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/) in a separate terminal.

```sh
cloudflared tunnel --url http://127.0.0.1:15000
```

Run `python3 send_test_webhook_with_cloudflare.py` and paste your tunnel's HTTPS URL at the prompt. The script adds `/webhook` for you. For the [TradingView webhook](https://www.tradingview.com/support/solutions/43000529348-how-to-configure-webhook-alerts/), choose **Any alert() function call** and enter the full URL including `/webhook` under **Notifications → Webhook URL**.

**For short demonstrations only.** Anyone with the tunnel URL can send messages. The receiver trusts incoming JSON and does not authenticate senders or limit request sizes. Use sample data, keep the URL private and stop the tunnel with Ctrl+C when you finish. Leave credentials and trade execution out of this demo.

© james16684
