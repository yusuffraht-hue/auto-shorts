import unittest

from shots import plan
from trend_video import google_topic


class AnimationPlanTests(unittest.TestCase):
    def test_picks_prop_and_preserves_explicit_scene_location(self):
        story = {"scenes": [
            {"line": "Rain fell on the bench by the library.", "image_prompt": "park at the library steps"},
            {"line": "A cart lifted from the pavement.", "image_prompt": "market with a cart"},
            {"line": "Both banks shared the bridge.", "image_prompt": "street overlooking a river"},
        ]}
        shots = plan(story, animation=True)["shots"]
        self.assertEqual((shots[0]["setting"], shots[0]["prop"], shots[0]["effect"]),
                         ("park", "bench", "rain"))
        self.assertEqual((shots[1]["prop"], shots[1]["effect"]), ("cart", "lift"))
        self.assertEqual(shots[2]["prop"], "map")
        self.assertEqual(shots[0]["chars"][0], shots[2]["chars"][0])

    def test_google_feed_uses_only_reviewed_explainers(self):
        class Reply:
            content = (b"<rss><channel><item><title>Unrelated show</title></item>"
                       b"<item><title>Firefox browser</title></item></channel></rss>")
            def raise_for_status(self):
                pass

        def get(*args, **kwargs):
            return Reply()

        topic = google_topic(set(), get)
        self.assertEqual(topic["key"], "browser")
        self.assertEqual(topic["signal"], "Google Trends Canada")
        self.assertIsNone(google_topic({topic["content_key"]}, get))
