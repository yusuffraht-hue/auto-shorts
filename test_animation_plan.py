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

    def test_authored_library_return_stages_visible_lunchbox(self):
        story = {"scenes": [
            {"line": "The library returned Nora's lunch twice.",
             "image_prompt": "library a yellow lunchbox slides from a silver return slot"},
            {"line": "She found her card.", "image_prompt": "library an open yellow lunchbox"},
        ]}
        actual = plan(story, animation=True)["shots"]
        self.assertEqual((actual[0]["camera"], actual[0]["prop"], actual[0]["effect"]),
                         ("medium", "lunchbox", "return_slide"))
        self.assertNotIn("effect", actual[-1])
        self.assertEqual(plan(story)["shots"][0]["camera"], "wide")

    def test_lunchbox_opening_and_card_reveal_preserve_continuity(self):
        story = {"scenes": [
            {"line": "She opens her sandwich box beside returned books.",
             "image_prompt": "library Nora opens a yellow sandwich box beside books"},
            {"line": "Inside waited yesterday's missing library card.",
             "image_prompt": "library a missing library card rests inside the yellow lunchbox"},
        ]}
        result = plan(story, animation=True)["shots"]
        self.assertEqual([(x["prop"], x["effect"], x["camera"]) for x in result],
                         [("lunchbox", "open_lid", "medium"), ("lunchbox", "card_reveal", "closeup")])

    def test_return_staging_requires_explicit_visual_action(self):
        story = {"scenes": [
            {"line": "A lunchbox slides from the return slot.", "image_prompt": "library open books"},
            {"line": "She ate lunch.", "image_prompt": "library a yellow lunchbox on a bench"},
            {"line": "Someone returns lunch.", "image_prompt": "park a lunchbox slides from a return slot"},
        ]}
        for shot in plan(story, animation=True)["shots"]:
            self.assertNotEqual(shot.get("effect"), "return_slide")

    def test_only_explicit_library_cart_directions_enable_grounded_route(self):
        story = {"scenes": [
            {"line": "It follows the route.", "image_prompt": "library a rolling cart follows bright arrows across tiles"},
            {"line": "It takes the books.", "image_prompt": "library books ride a small cart toward wooden stairs"},
            {"line": "A cart follows arrows.", "image_prompt": "market a stationary cart near arrows"},
            {"line": "A cart follows arrows.", "image_prompt": "library a stationary cart beside a table"},
        ]}
        shots = plan(story, animation=True)["shots"]
        self.assertEqual([x.get("effect") for x in shots], ["cart_route", "cart_books", None, None])

    def test_library_cart_clues_select_explicit_cause_and_correction(self):
        story = {"scenes": [
            {"line": "A wheel slips.", "image_prompt": "library a cart wheel catches loose tape"},
            {"line": "She traces it.", "image_prompt": "library Nora traces a crooked arrow toward stacked yellow lunchboxes"},
            {"line": "She fixes it.", "image_prompt": "library Nora presses a painted arrow beneath the returns shelf"},
            {"line": "A wheel catches tape.", "image_prompt": "library books on the shelf"},
        ]}
        actual = plan(story, animation=True)["shots"]
        self.assertEqual([x.get("effect") for x in actual],
                         ["cart_tape", "arrow_wrong", "arrow_correct", None])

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
