# Episode 5 · Advanced Webhooks, Part 1

[Read the article on Medium](https://appnologyjames.medium.com/upgrade-your-trading-with-tradingview-and-ai-integration-advanced-webhooks-pt-1-a95c896d2c68) · [Open the Python orchestrator](./orchestrator.py) · [Open the Rust receiver](./rust_receiver/src/main.rs)

In [Episode 4](../Ep4%3ATradingView_Webhooks/), the receiver printed a message when an alert arrived. Now you’ll check that the alert carries your shared secret before accepting it. Python starts the Rust receiver, sends sample alerts and checks the responses.

Everything in this episode runs on your computer. Leave the Cloudflare tunnel closed. You can complete all five checks without a TradingView account.

## Run the example

You’ll need Python 3.12 or later and Rust 1.93 or later with Cargo. Stop the Episode 4 receiver if it’s still using port `15000`.

Open a terminal in the folder containing `orchestrator.py` and `webhook_tester.py`. Keep `rust_receiver/` alongside them. If you’re copying the files individually, preserve the paths in the table below.

### 1. Set up Python

On macOS or Linux, run

```sh
python3 -m venv .venv
source .venv/bin/activate
```

On Windows, use PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the three packages in the active environment.

```sh
python -m pip install httpx python-dotenv rich
```

### 2. Create a local secret

Run this once to create `.env` beside the Python scripts. It sets `WEBHOOK_PORT` to `15000` and generates a random `WEBHOOK_SECRET` without printing it.

```sh
python -c "import secrets; open('.env', 'x').write('WEBHOOK_PORT=15000\nWEBHOOK_SECRET=' + secrets.token_hex(32) + '\n')"
```

If `.env` already exists, the command leaves it untouched. Check that it contains both settings, one per line. Keep the file private. Both Python and Rust read this same file.

### 3. Start the receiver and run the checks

```sh
python orchestrator.py
```

Cargo builds the receiver on the first run. Once the receiver is listening at `http://127.0.0.1:15000/webhook`, the tester sends four requests and measures how quickly the first one returns.

| Check | Expected result |
| --- | --- |
| Valid alert with the correct secret | HTTP 200 and `accepted` |
| Response time for the valid alert | Under three seconds |
| Missing secret | HTTP 401 |
| Incorrect secret | HTTP 401 |
| Malformed JSON | HTTP 400 |

**The three rejections are expected.** A successful run ends with these lines and leaves the receiver listening.

```text
5 of 5 tests passed.

Receiver ready. Type closingbell and press Enter to stop.
```

To repeat the checks, open a second terminal in the same folder, activate the virtual environment and run `python webhook_tester.py`. To stop the receiver, type `closingbell` in the first terminal and press Enter.

## Code in article order

| Step | File | Purpose | Gist |
| --- | --- | --- | --- |
| 2.2 | [webhook_tester.py](./webhook_tester.py) | Sends local sample alerts and checks the replies. | [Tester](https://gist.github.com/jimtin/ac6833c26985f051ec11e2b9db43f6fd) |
| 3.3 | [rust_receiver/Cargo.toml](./rust_receiver/Cargo.toml) | Declares the Rust dependencies. | [Cargo manifest](https://gist.github.com/jimtin/e500a0c85e0e719420a37b4b4ed8c6f9) |
| 3.4 | [rust_receiver/src/main.rs](./rust_receiver/src/main.rs) | Checks the secret and alert fields, then prints a summary. | [Receiver](https://gist.github.com/jimtin/4041f3c7c7e4edd280401e92b7763d96) |
| 4.2 | [orchestrator.py](./orchestrator.py) | Builds, starts, tests and stops the receiver. | [Orchestrator](https://gist.github.com/jimtin/8a7a9a50e9652244a563c0caf39d249e) |

The [Cargo lockfile](./rust_receiver/Cargo.lock) records the Rust package versions used for this example.

To check the setup from a fresh copy, run `python -m unittest discover -s tests -v`. The [tests](./tests/test_webhooks.py) use a temporary folder and their own secret, so your local `.env` stays untouched.

**Next up in Part 2** — Connect the receiver to TradingView through Cloudflare and save incoming alerts. The [Episode 3 JSON indicator](../Ep3%3ASMA_Alerts/sma-alert-json.pine) omits the secret, so this receiver will reject its message as written.

[All episodes](../README.md) · [Previous episode](../Ep4%3ATradingView_Webhooks/)
