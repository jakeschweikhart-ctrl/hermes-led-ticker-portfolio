import unittest
from datetime import datetime, timezone
from hermes.core import WIDTH, HEIGHT, MODES, Settings, active_mode, frame
from hermes.demo import render, render_offline, snapshots


class FrameTests(unittest.TestCase):
    def test_all_modes(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                result = frame(Settings(mode=mode))
                self.assertEqual((result["width"], result["height"]), (WIDTH, HEIGHT))
                self.assertEqual(result["mode"], mode)
                self.assertTrue(result["value"])

    def test_synthetic_feeds(self):
        market = frame(Settings(mode="market"))
        self.assertIn("DEMO", market["label"])
        for ticker in ("PG", "KR", "FITB", "CTAS", "CINF"):
            self.assertIn(ticker, market["value"] + " " + market["detail"])
        score = frame(Settings(mode="scoreboard"))
        self.assertIn("SIMULATED", score["detail"])
        for team in ("BENGALS", "REDS", "BEARCATS", "FC CINCINNATI"):
            self.assertIn(team, score["value"] + " " + score["detail"])

    def test_clock_injection(self):
        result = frame(Settings(mode="countdown"), now=datetime(2029, 12, 31, 22, 30, tzinfo=timezone.utc))
        self.assertEqual(result["value"], "0D 01H 30M 00S")

    def test_countdown_saturates(self):
        result = frame(Settings(mode="countdown"), now=datetime(2031, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(result["value"], "0D 00H 00M 00S")

    def test_scrolling(self):
        s = Settings(mode="message", message="X"*96)
        self.assertGreater(frame(s, 0)["offset"], frame(s, 1)["offset"])

    def test_invalid_configs(self):
        for item in (None, [], {"mode":[]}, {"mode":"unknown"}, {"duration":True},
                     {"duration":1}, {"message":"\n"}, {"message":""},
                     {"message":"x"*97}, {"unexpected":5}):
            with self.subTest(item=item):
                with self.assertRaises(ValueError):
                    Settings.from_mapping(item)

    def test_playlist_wrap(self):
        p = ("scoreboard", "message")
        self.assertEqual(active_mode(p, 0, 8), "scoreboard")
        self.assertEqual(active_mode(p, 8, 8), "message")
        self.assertEqual(active_mode(p, 16, 8), "scoreboard")

    def test_invalid_time(self):
        for t in (-1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                frame(Settings(), t)

    def test_export_uses_shared_model(self):
        result = render_offline()
        self.assertNotIn("const offlineFrames = null;", result)
        self.assertIn(snapshots()["market"]["value"], result)
        self.assertIn("LOCAL TIMER", result)
        self.assertIn("00H 01M 00S", result)
        self.assertEqual(render_offline(), result)

    def test_demo_svg(self):
        self.assertIn("Concept preview only", render())
        self.assertNotIn("<script", render())


if __name__ == "__main__":
    unittest.main()
