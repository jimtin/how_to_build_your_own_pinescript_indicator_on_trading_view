# How to Build Your Own TradingView Indicators in PineScript
# Episode 5 — "Build Our Webhook Tester" by AppnologyJames
# Article URL: https://appnologyjames.medium.com/upgrade-your-trading-with-tradingview-and-ai-integration-advanced-webhooks-pt-1-a95c896d2c68
# Main GitHub repo: https://github.com/jimtin/how_to_build_your_own_pinescript_indicator_on_trading_view

import json
import sys
from pathlib import Path
from time import perf_counter

import httpx
from dotenv import dotenv_values
from rich import print


# Load and validate the configuration
def load_config():
    env_file = Path(__file__).resolve().with_name(".env")

    if not env_file.is_file():
        sys.exit("ERROR: Create a .env file in the same folder as webhook_tester.py.")

    config = dotenv_values(env_file, interpolate=False)

    port = config.get("WEBHOOK_PORT")
    secret = config.get("WEBHOOK_SECRET")

    errors = []

    if not port:
        errors.append("WEBHOOK_PORT is missing. Add WEBHOOK_PORT=15000 to your .env file.")
    elif not port.isascii() or not port.isdigit() or len(port) > 5 or not 1 <= int(port) <= 65535:
        errors.append("WEBHOOK_PORT must be a number between 1 and 65535.")

    if not secret or not secret.strip():
        errors.append("WEBHOOK_SECRET is missing. Add your secret to the .env file.")
    elif len(secret) > 256 or not secret.isprintable():
        errors.append("WEBHOOK_SECRET must contain 1–256 printable characters.")

    if errors:
        print("[bold red]Configuration Error[/bold red]")
        for error in errors:
            print(f"[red]✗ {error}[/red]")
        sys.exit(1)

    return f"http://127.0.0.1:{int(port)}/webhook", secret


# Display the result of each test
def check(name, passed, suggestion):
    if passed:
        print(f"[green]✓ PASS[/green] {name}")
    else:
        print(f"[red]✗ FAIL[/red] {name}")
        print(f"  [yellow]{suggestion}[/yellow]")

    return passed


# Read the receiver's JSON response
def read_response(response):
    try:
        data = response.json()
        return data if isinstance(data, dict) else {}
    except ValueError:
        return {}


# Run the webhook tests
def run_tests():
    url, secret = load_config()
    results = []

    print(f"\n[bold cyan]Testing {url}[/bold cyan]\n")

    # Create a realistic TradingView alert
    alert = {
        "direction": "bullish",
        "symbol": "USDJPY",
        "timeframe": "15",
        "price": 152.350,
        "sma1": 152.285,
        "sma2": 152.270,
        "secret": secret
    }

    with httpx.Client(timeout=3, trust_env=False) as client:

        # Confirm we have connected to the correct receiver
        response = client.options(url, headers={"Connection": "close"})

        if (
            response.status_code != 204
            or response.headers.get("X-Webhook-Receiver") != "TradeOxy"
        ):
            print("[red]✗ The correct webhook receiver was not found.[/red]")
            print("Check that the Rust receiver is running on the correct port.")
            sys.exit(1)

        print("[green]✓ TradeOxy webhook receiver detected.[/green]\n")

        # Test 1: Accept a valid TradingView alert
        start = perf_counter()
        response = client.post(url, json=alert)
        elapsed = perf_counter() - start

        accepted = (
            response.status_code == 200
            and read_response(response).get("status") == "accepted"
        )

        results.append(check(
            "Accept a valid TradingView alert",
            accepted,
            f"HTTP {response.status_code}. Check your secret and receiver configuration."
        ))

        # Test 2: Respond within three seconds
        results.append(check(
            f"Respond within three seconds ({elapsed:.3f} seconds)",
            elapsed < 3,
            "Check your receiver for processing delays."
        ))

        if not accepted:
            sys.exit("Resolve the valid alert failure before testing invalid messages.")

        # Test 3: Reject an alert without a secret
        missing_secret = alert.copy()
        missing_secret.pop("secret")

        response = client.post(url, json=missing_secret)

        results.append(check(
            "Reject a missing secret",
            response.status_code == 401,
            "Ensure your receiver requires a secret for every alert."
        ))

        # Test 4: Reject an alert with an incorrect secret
        wrong_secret = alert.copy()
        wrong_secret["secret"] = "incorrect" if secret != "incorrect" else "wrong"

        response = client.post(url, json=wrong_secret)

        results.append(check(
            "Reject an incorrect secret",
            response.status_code == 401,
            "Ensure your receiver validates the supplied secret."
        ))

        # Test 5: Reject invalid JSON
        invalid_json = json.dumps(alert)[:-1]

        response = client.post(
            url,
            content=invalid_json,
            headers={"Content-Type": "application/json"}
        )

        results.append(check(
            "Reject invalid JSON",
            response.status_code == 400,
            "Ensure your receiver rejects malformed JSON."
        ))

    # Display the final results
    passed = sum(results)
    colour = "green" if all(results) else "red"

    print(f"\n[bold {colour}]{passed} of {len(results)} tests passed.[/bold {colour}]")

    return 0 if all(results) else 1


# Run the tester and handle connection errors
if __name__ == "__main__":
    try:
        sys.exit(run_tests())

    except httpx.ConnectError:
        print("[bold red]✗ No webhook receiver detected.[/bold red]")
        print("Start your Rust receiver and check WEBHOOK_PORT in your .env file.")
        sys.exit(1)

    except httpx.TimeoutException:
        print("[bold red]✗ The receiver timed out.[/bold red]")
        print("Check that your receiver can respond within three seconds.")
        sys.exit(1)

    except httpx.HTTPError:
        print("[bold red]✗ A communication error occurred.[/bold red]")
        print("Check your webhook receiver and try again.")
        sys.exit(1)
