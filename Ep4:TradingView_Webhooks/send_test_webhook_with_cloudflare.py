# How to Build Your Own TradingView Indicators in PineScript
# Episode 4 — "How To Send TradingView Alerts Anywhere (Even Your Local Computer) With Webhooks" by AppnologyJames
# Article URL: https://appnologyjames.medium.com/how-to-send-tradingview-alerts-anywhere-even-your-local-computer-with-webhooks-9329415e39b7
# Main GitHub repo: https://github.com/jimtin/how_to_build_your_own_pinescript_indicator_on_trading_view

import json
import urllib.error
import urllib.request
from contextlib import closing
from http.client import HTTPConnection, HTTPException
from urllib.parse import urlsplit

# Try the starting port, then up to three more ports if there is a conflict
start_port = 15000
max_retries = 3

# Create a fake TradingView alert
alert = {
    "direction": "bullish",
    "symbol": "USDJPY",
    "timeframe": "15",
    "price": 152.350,
    "sma1": 152.285,
    "sma2": 152.270
}


def main():
    data = json.dumps(alert).encode("utf-8")

    for port in range(start_port, start_port + max_retries + 1):
        print(f"Trying port {port}...", flush=True)

        try:
            with closing(HTTPConnection("127.0.0.1", port, timeout=10)) as connection:
                connection.connect()
                print(f"Connected to port {port}.", flush=True)

                connection.request(
                    "POST", "/webhook",
                    body=data,
                    headers={"Content-Type": "application/json"}
                )
                response = connection.getresponse()

                # Another application may have rejected our test webhook
                if response.status in (403, 404, 405):
                    print(f"Possible port conflict on {port} (HTTP {response.status}).")
                    continue

                if 200 <= response.status < 300:
                    print(f"Webhook request successful (HTTP {response.status} {response.reason}).")
                else:
                    print(f"HTTP {response.status} {response.reason}")
                message = response.read().decode("utf-8", errors="replace").strip()
                print(message or "Empty response.")
                return

        except ConnectionRefusedError:
            print("Connection refused. No webhook receiver available.")
            return
        except (OSError, HTTPException) as error:
            print(f"Could not complete the request on port {port}: {error}")
            return

    print(f"Stopped after {max_retries} retries.")


# Send a webhook to a Cloudflare URL
def send_cloudflare_webhook(url):
    try:
        # Accept a tunnel URL with or without /webhook
        parts = urlsplit(url)
        if parts.scheme != "https" or not parts.hostname or parts.username is not None:
            print("Please enter a valid HTTPS URL.")
            return

        path = parts.path.rstrip("/").removesuffix("/webhook") + "/webhook"
        url = parts._replace(path=path, fragment="").geturl()

        request = urllib.request.Request(
            url=url,
            data=json.dumps(alert).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=10) as response:
            print(f"Webhook request successful (HTTP {response.status}).")
            print(response.read().decode("utf-8", errors="replace"))
    except (urllib.error.URLError, ValueError, OSError, HTTPException) as error:
        print(f"Webhook request failed: {error}")


if __name__ == "__main__":
    url = input("Enter your Cloudflare URL or press Enter to test locally: ").strip()

    if not url:
        main()
    else:
        send_cloudflare_webhook(url)
