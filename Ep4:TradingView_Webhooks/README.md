# Episode 4 · Receive TradingView webhooks in Python

[Read the article on Medium](https://appnologyjames.medium.com/how-to-send-tradingview-alerts-anywhere-even-your-local-computer-with-webhooks-9329415e39b7) · [Open the Python receiver](./webhook_receiver.py) · [Get the Episode 3 JSON indicator](../Ep3%3ASMA_Alerts/sma-alert-json.pine)

## Test the receiver on your computer

Save the Python files from this folder together. Use Python 3.9 or later. All four scripts use the standard library. Open two terminals in the folder where you saved them.

Start the receiver in **Terminal 1** and leave it running.

```sh
python3 webhook_receiver.py
```

Send a sample USDJPY alert from **Terminal 2**.

```sh
python3 send_test_webhook_with_retries.py
```

Both terminals should print the same message. The receiver prints it once and sends it back to the sender.

```text
Bullish alert for USDJPY at a price of 152.350 received
```

The receiver listens at `http://127.0.0.1:15000/webhook`. If you see **Connection refused**, check that the receiver is running in the first terminal. If another program is using port 15000, free that port before starting the receiver.

## Connect TradingView

1. With the receiver running, start a [Cloudflare Quick Tunnel](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/) in a separate terminal.

   ```sh
   cloudflared tunnel --url http://127.0.0.1:15000
   ```

2. Run `python3 send_test_webhook_with_cloudflare.py` and paste the HTTPS address Cloudflare gives you. The sender adds `/webhook` for you. Check that you get the same USDJPY message.
3. In TradingView, use the [Episode 3 JSON script](../Ep3%3ASMA_Alerts/sma-alert-json.pine) and select **Any alert() function call**. Under **Notifications → Webhook URL**, paste the full HTTPS address **including `/webhook`**. [TradingView’s webhook guide](https://www.tradingview.com/support/solutions/43000529348-how-to-configure-webhook-alerts/) covers the account requirements.
4. Save the alert. The next confirmed crossover sends the symbol, direction and price to your receiver.

**Keep the tunnel URL private.** Anyone with it can send data to this demo receiver. It trusts incoming JSON and has no authentication or request size limit. Use it for short tests with sample data. Keep credentials and trade execution out of the demo, and stop the tunnel with **Ctrl+C** when you finish.

## Code in article order

| Step | Python file | What it does | Gist |
| --- | --- | --- | --- |
| 1.2 | [First sender](./send_test_webhook.py) | Posts one sample alert to port 15000. | [Sample alert](https://gist.github.com/jimtin/a319e1dc05c91950967371095a60a134) |
| 1.2 | [Sender with retries](./send_test_webhook_with_retries.py) | Tries up to three more ports after HTTP 403, 404 or 405. A refused connection stops the script. | [Port retries](https://gist.github.com/jimtin/4a5f3b46658cbace48281cd9bad249f3) |
| 1.3 | [Receiver](./webhook_receiver.py) | Reads the JSON, prints the message and returns it to the sender. | [Webhook receiver](https://gist.github.com/jimtin/52a3a7bb9d9447459fadc923ac30bf02) |
| 2.3 | [Cloudflare sender](./send_test_webhook_with_cloudflare.py) | Tests an HTTPS tunnel. Press Enter at the prompt to test locally. | [Tunnel test](https://gist.github.com/jimtin/5292c2ff51b10978063f0958d1287be6) |

[All episodes](../README.md) · [Previous: Set up TradingView alerts](../Ep3%3ASMA_Alerts/)
