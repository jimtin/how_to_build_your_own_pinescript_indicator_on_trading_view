# How to Build Your Own TradingView Indicators in PineScript
# Episode 4 — "How To Send TradingView Alerts Anywhere (Even Your Local Computer) With Webhooks" by AppnologyJames
# Article URL: https://appnologyjames.medium.com/how-to-send-tradingview-alerts-anywhere-even-your-local-computer-with-webhooks-9329415e39b7
# Main GitHub repo: https://github.com/jimtin/how_to_build_your_own_pinescript_indicator_on_trading_view

import json
from http.server import HTTPServer, BaseHTTPRequestHandler

# Define the webhook receiver
class WebhookReceiver(BaseHTTPRequestHandler):

    # Handle incoming POST requests
    def do_POST(self):
        if self.path != "/webhook":
            self.send_error(404)
            return

        # Read the incoming webhook
        length = int(self.headers["Content-Length"])
        alert = json.loads(self.rfile.read(length))

        # Extract the relevant details
        direction = alert["direction"].capitalize()
        symbol = alert["symbol"]
        price = alert["price"]

        # Create and print the message
        message = f"{direction} alert for {symbol} at a price of {price:.3f} received"
        print(message)

        # Send a successful response
        self.send_response(200)
        self.end_headers()
        self.wfile.write(message.encode("utf-8"))

# Start the webhook receiver
server = HTTPServer(("127.0.0.1", 15000), WebhookReceiver)
print("Webhook receiver running on port 15000...")
server.serve_forever()
