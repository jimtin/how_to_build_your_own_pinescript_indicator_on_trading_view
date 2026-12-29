"""Exercise the Episode 4 scripts with local HTTP and simulated tunnel requests."""

import json
import runpy
import unittest
from contextlib import closing, redirect_stderr, redirect_stdout
from http.client import HTTPConnection
from http.server import HTTPServer
from io import StringIO
from pathlib import Path
from threading import Thread
from unittest.mock import Mock, patch
from urllib.request import ProxyHandler, build_opener

EPISODE = Path(__file__).resolve().parents[1]
BASIC = "send_test_webhook.py"
RETRIES = "send_test_webhook_with_retries.py"
TUNNEL = "send_test_webhook_with_cloudflare.py"
MESSAGE = "Bullish alert for USDJPY at a price of 152.350 received"


def run_sender(script, url=""):
    with patch("builtins.input", return_value=url), redirect_stdout(StringIO()) as output:
        runpy.run_path(str(EPISODE / script), run_name="__main__")
    return output.getvalue()


class ReceiverTests(unittest.TestCase):
    def setUp(self):
        # Let the script bind its real socket, then run its loop in a test thread.
        with patch.object(HTTPServer, "serve_forever"), redirect_stdout(StringIO()):
            server = runpy.run_path(str(EPISODE / "webhook_receiver.py"))["server"]
        self.addCleanup(server.server_close)
        self.assertEqual(server.server_address, ("127.0.0.1", 15000))
        thread = Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        self.addCleanup(thread.join, 2)
        self.addCleanup(server.shutdown)

    def test_all_three_senders_locally(self):
        local = build_opener(ProxyHandler({}))
        with patch("urllib.request.urlopen", local.open), redirect_stderr(StringIO()):
            for script in (BASIC, RETRIES, TUNNEL):
                with self.subTest(script=script):
                    output = run_sender(script)
                    # The receiver prints the alert and the sender prints its reply.
                    self.assertEqual(output.splitlines().count(MESSAGE), 2)
                    self.assertIn("200" if script == BASIC else "HTTP 200 OK", output)

    def test_bearish_and_wrong_path(self):
        body = json.dumps({"direction": "bearish", "symbol": "EURJPY", "price": 160})
        for path, status in [("/webhook", 200), ("/wrong", 404)]:
            with closing(HTTPConnection("127.0.0.1", 15000, timeout=3)) as client:
                with redirect_stderr(StringIO()), redirect_stdout(StringIO()) as output:
                    client.request("POST", path, body, {"Content-Type": "application/json"})
                    response = client.getresponse()
                    self.assertEqual(response.status, status)
                    reply = response.read().decode()
                if status == 200:
                    self.assertEqual(reply, "Bearish alert for EURJPY at a price of 160.000 received")
                    self.assertEqual(output.getvalue().strip(), reply)
                else:
                    self.assertEqual(output.getvalue(), "")


class SenderTests(unittest.TestCase):
    def test_import_does_not_prompt_or_send(self):
        with patch("builtins.input") as prompt, patch("http.client.HTTPConnection") as http, \
                patch("urllib.request.urlopen") as send:
            for script in (RETRIES, TUNNEL):
                module = runpy.run_path(str(EPISODE / script))
                self.assertTrue(callable(module["main"]))
            prompt.assert_not_called()
            http.assert_not_called()
            send.assert_not_called()

    def test_local_retries_and_stop_conditions(self):
        cases = [
            ([403, 404, 405, 200], "Webhook request successful"),
            ([403] * 4, "Stopped after 3 retries"),
            ([500], "HTTP 500"),
            ([ConnectionRefusedError()], "Connection refused"),
            ([TimeoutError()], "Could not complete the request"),
        ]
        for script in (RETRIES, TUNNEL):
            for results, expected in cases:
                with self.subTest(script=script, results=results), patch("http.client.HTTPConnection") as http:
                    connection = http.return_value
                    connection.getresponse.side_effect = [
                        Mock(status=r, read=lambda: b"") if isinstance(r, int) else r
                        for r in results
                    ]
                    output = run_sender(script)
                    self.assertIn(expected, output)
                    ports = [call.args[1] for call in http.call_args_list]
                    self.assertEqual(ports, list(range(15000, 15000 + len(results))))

    @patch("urllib.request.urlopen")
    def test_tunnel_payload(self, send):
        response = send.return_value.__enter__.return_value
        response.status = 200
        response.read.return_value = MESSAGE.encode()
        for suffix in ("", "/", "/webhook", "/webhook/"):
            send.reset_mock()
            output = run_sender(TUNNEL, "https://example.invalid" + suffix)
            send.assert_called_once()
            request = send.call_args.args[0]
            self.assertEqual(request.full_url, "https://example.invalid/webhook")
            self.assertEqual(request.get_method(), "POST")
            self.assertEqual(request.get_header("Content-type"), "application/json")
            self.assertEqual(json.loads(request.data), {
                "direction": "bullish", "symbol": "USDJPY", "timeframe": "15",
                "price": 152.35, "sma1": 152.285, "sma2": 152.27,
            })
            self.assertIn(MESSAGE, output)

    @patch("urllib.request.urlopen")
    def test_bad_url_and_tunnel_failure(self, send):
        for url in ("http://example.invalid", "https://", "https://user@example.invalid"):
            self.assertIn("valid HTTPS URL", run_sender(TUNNEL, url))
        send.assert_not_called()
        send.side_effect = TimeoutError()
        self.assertIn("Webhook request failed", run_sender(TUNNEL, "https://example.invalid"))
        send.assert_called_once()


if __name__ == "__main__":
    unittest.main()
