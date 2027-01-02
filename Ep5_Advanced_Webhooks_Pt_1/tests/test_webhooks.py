"""Run the Episode 5 launcher against a temporary copy and a private test secret."""

import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EPISODE = Path(__file__).resolve().parents[1]
HOST = "127.0.0.1"


class WebhookTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        for name in (
            "orchestrator.py",
            "webhook_tester.py",
            "rust_receiver/Cargo.toml",
            "rust_receiver/Cargo.lock",
            "rust_receiver/src/main.rs",
        ):
            target = self.folder / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(EPISODE / name, target)

    def launch(self, port=None):
        secret = secrets.token_hex(32)
        if port is not None:
            (self.folder / ".env").write_text(
                f"WEBHOOK_PORT={port}\nWEBHOOK_SECRET={secret}\n", encoding="utf-8"
            )
        result = subprocess.run(
            [sys.executable, "orchestrator.py"],
            cwd=self.folder,
            input="closingbell\n",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            timeout=360,
            check=False,
        )
        self.assertFalse(secret in result.stdout, "The receiver printed the test secret")
        return result

    def test_missing_config_stops_before_build(self):
        result = self.launch()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(".env", result.stdout)
        self.assertNotIn("Building the Rust receiver", result.stdout)

    def test_invalid_port_stops_before_build(self):
        result = self.launch(65536)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("WEBHOOK_PORT", result.stdout)
        self.assertNotIn("Building the Rust receiver", result.stdout)

    def test_local_alerts_and_shutdown(self):
        with socket.socket() as reservation:
            reservation.bind((HOST, 0))
            port = reservation.getsockname()[1]

        result = self.launch(port)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("5 of 5 tests passed.", result.stdout)
        self.assertIn("Bullish alert for USDJPY at a price of 152.350 received", result.stdout)
        self.assertEqual(result.stdout.count("HTTP 401 |"), 2)
        self.assertIn("HTTP 400 |", result.stdout)
        self.assertIn("Receiver stopped.", result.stdout)
        with socket.socket() as probe:
            probe.settimeout(1)
            self.assertNotEqual(probe.connect_ex((HOST, port)), 0)


if __name__ == "__main__":
    unittest.main()
