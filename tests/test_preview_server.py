"""Exercise the real standard-library HTTP routes on an ephemeral local port."""
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from http.client import HTTPConnection
from hermes.preview_server import PreviewHandler


class PreviewServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("localhost", 0), PreviewHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def request(self, method, path, payload=None):
        conn = HTTPConnection("localhost", self.server.server_port, timeout=2)
        try:
            conn.request(method, path, body=payload, headers={"Content-Type":"application/json"})
            response = conn.getresponse()
            return response.status, response.read()
        finally:
            conn.close()

    def test_page(self):
        code, body = self.request("GET", "/")
        self.assertEqual(code, 200)
        self.assertIn(b"LED matrix ticker", body)

    def test_post(self):
        code, body = self.request("POST", "/api/frame", '{"mode":"message","message":"HELLO"}')
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["value"], "HELLO")

    def test_ambient_modes(self):
        """Verify the default dependency-free server accepts both new display modes."""
        for mode in ("aquarium", "riverfront"):
            code, body = self.request("POST", "/api/frame", json.dumps({"mode": mode}))
            with self.subTest(mode=mode):
                self.assertEqual(code, 200)
                result = json.loads(body)
                self.assertEqual(result["mode"], mode)
                self.assertEqual((result["width"], result["height"]), (512, 32))

    def test_paths_and_validation(self):
        for method,path,payload,status in (("GET","/missing",None,404),
            ("POST","/api/frame","not json",400),
            ("POST","/api/frame",'{"mode":"wrong"}',400),
            ("POST","/api/frame","x"*4097,400)):
            with self.subTest(path=path,payload=payload[:10] if payload else None):
                self.assertEqual(self.request(method,path,payload)[0],status)
