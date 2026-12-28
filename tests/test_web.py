"""Flask adapter integration checks; skipped only when Flask is unavailable."""
import importlib.util
import unittest
from hermes.web import create_app

@unittest.skipUnless(importlib.util.find_spec("flask"), "Flask not installed")
class WebTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_index(self):
        # Close the streamed file response once its content has been checked.
        response = self.client.get("/")
        try:
            self.assertEqual(response.status_code, 200)
            self.assertIn(b"Hermes", response.data)
        finally:
            response.close()

    def test_valid_frame(self):
        response = self.client.post("/api/frame", json={"mode":"message","message":"TEST"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["value"], "TEST")

    def test_ambient_modes(self):
        """Both original ambient modes pass API validation and return 512×32 metadata."""
        for mode in ("aquarium", "riverfront"):
            with self.subTest(mode=mode):
                with self.client.post("/api/frame", json={"mode": mode}) as response:
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.json["mode"], mode)
                    self.assertEqual((response.json["width"], response.json["height"]), (512, 32))

    def test_rejects_invalid_data(self):
        self.assertEqual(self.client.post("/api/frame", json={"mode":"invalid"}).status_code, 400)
        self.assertEqual(self.client.post("/api/frame", data="oops").status_code, 400)
