# How to Build Your Own TradingView Indicators in PineScript
# Episode 5 — "Orchestrate Our Webhooks" by AppnologyJames
# Article URL: https://appnologyjames.medium.com/upgrade-your-trading-with-tradingview-and-ai-integration-advanced-webhooks-pt-1-a95c896d2c68
# Main GitHub repo: https://github.com/jimtin/how_to_build_your_own_pinescript_indicator_on_trading_view

import json
import signal
import subprocess
import sys
from pathlib import Path
from threading import Event, Thread

ROOT = Path(__file__).resolve().parent
RUST = ROOT / "rust_receiver"
TESTER = ROOT / "webhook_tester.py"


def build_receiver():
    """Ask Cargo for the path of the executable it just built."""
    command = ["cargo", "build", "--bin", "rust_receiver", "--message-format=json-render-diagnostics"]
    if (RUST / "Cargo.lock").is_file():
        command.append("--locked")
    try:
        result = subprocess.run(
            command, cwd=RUST, check=True, stdout=subprocess.PIPE, text=True, timeout=300
        )
    except FileNotFoundError:
        raise RuntimeError("Install Rust and check that cargo --version works in this terminal.")
    except subprocess.TimeoutExpired:
        raise RuntimeError(
            "Cargo took over five minutes. Check your connection and run cargo build in rust_receiver."
        )
    except subprocess.CalledProcessError:
        raise RuntimeError("Rust compilation failed. Fix the Cargo error above and try again.")

    for line in result.stdout.splitlines():
        if not line.startswith("{"):
            continue
        message = json.loads(line)
        if (
            message.get("reason") == "compiler-artifact"
            and message.get("target", {}).get("name") == "rust_receiver"
            and message.get("executable")
        ):
            return message["executable"]
    raise RuntimeError("Cargo returned no executable. Check the package name in Cargo.toml.")


def stop_receiver(receiver):
    """Only stop the process we launched."""
    if receiver.poll() is not None:
        return
    receiver.terminate()
    try:
        receiver.wait(timeout=3)
    except subprocess.TimeoutExpired:
        print("The receiver did not stop within three seconds. Forcing it to close.")
        receiver.kill()
        receiver.wait()
    print("Receiver stopped.", flush=True)


def wait_for_receiver(receiver, url):
    """Confirm this process bound the port before testing anything on it."""
    listening = Event()

    def show_output():
        for line in receiver.stdout:
            print(line, end="", flush=True)
            if line.strip() == f"TradeOxy listening at {url}":
                listening.set()

    Thread(target=show_output, daemon=True).start()
    for _ in range(100):
        if receiver.poll() is not None:
            raise RuntimeError("Rust could not start. Check the error above and WEBHOOK_PORT in .env.")
        if listening.wait(0.1) and receiver.poll() is None:
            return
    raise RuntimeError("No startup confirmation after 10 seconds. Check main.rs and WEBHOOK_PORT.")


def run_checks():
    """The tester verifies the TradeOxy identifier before sending any alerts."""
    print("Running five checks. The last three alerts should be rejected.", flush=True)
    try:
        result = subprocess.run(
            [sys.executable, "-u", str(TESTER)],
            cwd=ROOT,
            check=False,
            stdin=subprocess.DEVNULL,
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("The tester timed out. Check the receiver output and run the tests again.")
    if result.returncode != 0:
        raise RuntimeError("Startup stopped. Fix the failed check above and try again.")


def monitor(receiver):
    """Read commands while still watching for a receiver crash."""
    closing = Event()

    def read_commands():
        try:
            for line in sys.stdin:
                if line.strip().lower() == "closingbell":
                    break
                print("Type closingbell and press Enter to stop.", flush=True)
        finally:
            closing.set()

    print("\nReceiver ready. Type closingbell and press Enter to stop.", flush=True)
    Thread(target=read_commands, daemon=True).start()
    while not closing.wait(0.2):
        if receiver.poll() is not None:
            raise RuntimeError(
                "The receiver stopped unexpectedly. Check its output and restart the launcher."
            )


def main():
    if not TESTER.is_file():
        raise RuntimeError("Put webhook_tester.py beside orchestrator.py.")
    if not (RUST / "Cargo.toml").is_file() or not (RUST / "src/main.rs").is_file():
        raise RuntimeError(
            "Put rust_receiver/Cargo.toml and rust_receiver/src/main.rs beside the tester."
        )

    print("Checking .env...", flush=True)
    try:
        from webhook_tester import load_config
    except ModuleNotFoundError:
        raise RuntimeError(
            "Activate your virtual environment and run python -m pip install httpx python-dotenv rich."
        )

    try:
        url, _ = load_config()
    except (OSError, UnicodeError):
        raise RuntimeError("Save .env as UTF-8 beside webhook_tester.py and check its permissions.")
    print("Building the Rust receiver...", flush=True)
    executable = build_receiver()
    print(f"Starting the receiver at {url}...", flush=True)
    receiver = subprocess.Popen(
        [executable],
        cwd=RUST,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        wait_for_receiver(receiver, url)
        run_checks()
        if receiver.poll() is not None:
            raise RuntimeError("The receiver exited during the tests. Check the output and try again.")
        monitor(receiver)
    finally:
        stop_receiver(receiver)


def interrupt(signum, frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    if hasattr(signal, "SIGHUP"):
        signal.signal(signal.SIGHUP, interrupt)
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except (RuntimeError, OSError, ValueError) as error:
        sys.exit(f"Error: {error}")
