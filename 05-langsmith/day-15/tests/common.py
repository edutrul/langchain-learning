"""Test setup: isolate SQLite files and forbid network traffic."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

DAY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DAY))

class OfflineCase(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.db = str(Path(self.directory.name) / "test.sqlite")
        self.http = self.enterContext(patch("requests.Session.request",
                                            side_effect=AssertionError("HTTP forbidden")))
        self.connect = self.enterContext(patch("socket.socket.connect",
                                               side_effect=AssertionError("Network forbidden")))
        self.dns = self.enterContext(patch("socket.getaddrinfo",
                                           side_effect=AssertionError("DNS forbidden")))

    def tearDown(self):
        self.assertEqual(self.http.call_count, 0, "An HTTP call was attempted")
        self.assertEqual(self.connect.call_count, 0, "A socket connection was attempted")
        self.assertEqual(self.dns.call_count, 0, "DNS was attempted")
