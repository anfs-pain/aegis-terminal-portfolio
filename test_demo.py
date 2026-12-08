from http.server import HTTPServer
from threading import Thread
from urllib.request import urlopen, Request
from urllib.error import HTTPError
import json
import unittest
from app import Handler, snapshot

class TerminalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.root = "http://127.0.0.1:" + str(cls.server.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_snapshot(self):
        self.assertEqual(len(snapshot("steady")["values"]), 12)
        self.assertNotEqual(snapshot("steady")["summary"], snapshot("variable")["summary"])

    def test_html_and_api_entrypoints(self):
        with urlopen(self.root) as response:
            self.assertIn(b"Aegis Terminal", response.read())
        with urlopen(self.root+"/api/snapshot?scenario=variable") as response:
            data = json.load(response)
        self.assertTrue(data["synthetic"])
        self.assertEqual(data["integrations"]["orders"], "disabled")

    def test_invalid_access(self):
        for suffix, code in [("/api/snapshot?scenario=no",400), ("/unknown",404)]:
            with self.assertRaises(HTTPError) as e:
                urlopen(self.root+suffix)
            self.assertEqual(e.exception.code, code)
        with self.assertRaises(HTTPError) as e:
            urlopen(Request(self.root+"/api/snapshot", method="POST"))
        self.assertEqual(e.exception.code,405)
