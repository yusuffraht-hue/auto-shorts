import unittest

from shots import plan, verify_visual_requirements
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

    def test_pair_of_dream_doors_stays_tied_to_explicit_authored_actions(self):
        story = {"scenes": [
            {"line": "I had one choice.", "image_prompt": "house two doors gold and blue stand at the choosing ceremony"},
            {"line": "My friend showed me inside.", "image_prompt": "house a friend holds the gold door open toward a warm room"},
            {"line": "I chose blue.", "image_prompt": "house two doors the hero chooses the blue door handle instead"},
            {"line": "I chose blue.", "image_prompt": "house a normal blue door stands near the bedroom wall"},
        ]}
        scenes = plan(story, animation=True)["shots"]
        self.assertEqual([s.get("effect") for s in scenes],
                         ["door_choice", "offer_gold_door", "choose_blue_door", None])

    def test_only_authored_dock_scarf_uses_the_dock_scene(self):
        story = {"scenes": [
            {"line": "I woke beside her red scarf.", "image_prompt": "dock a red scarf knots around a post above dark water"},
            {"line": "A scarf lay there.", "image_prompt": "house a red scarf knots around a post near a winter bed"},
        ]}
        planned = plan(story, animation=True)["shots"]
        self.assertEqual((planned[0]["setting"], planned[0]["prop"], planned[0]["effect"]),
                         ("dock", "scarf", "dock_scarf"))
        self.assertNotEqual(planned[1].get("prop"), "scarf")

    def test_authored_cast_identity_is_stable_across_roles_and_seeds(self):
        story = {"hero": "teal jacket and black hair",
                 "story_cast": {"sister": "yellow jacket, blue pants and brown hair"},
                 "scenes": [
                     {"line": "She chose the blue door.",
                      "image_prompt": "house my sister touches the blue door handle at night",
                      "visual_cast": ["sister"], "visual_requirements": {"lead": "sister"}},
                     {"line": "Someone grabbed the scarf.",
                      "image_prompt": "dock two different hands grab the same red scarf by a lantern",
                      "visual_cast": ["hero", "sister"], "visual_time": "night",
                      "visual_requirements": {"lead": "hero", "partner": "sister", "effect": "shared_scarf", "time": "night"}},
                 ]}
        first = plan(story, seed=13, animation=True)["shots"]
        replay = plan(story, seed=849, animation=True)["shots"]
        self.assertEqual(first[0]["chars"][0], first[1]["chars"][1])
        self.assertEqual(first[0]["chars"][0], replay[1]["chars"][1])
        verify_visual_requirements(story, replay)
        story["scenes"][1]["visual_cast"] = ["hero", "stranger"]
        with self.assertRaisesRegex(ValueError, "missing look for stranger"):
            plan(story, animation=True)

    def test_dock_warning_needs_authored_hush_and_bell_actions(self):
        story = {"scenes": [
            {"line": "My sister signaled me to stay quiet.", "image_prompt": "dock an older girl raises a finger to her lips"},
            {"line": "Wake up before the bell rings.", "image_prompt": "dock the older sister urgently points to a bell above water"},
            {"line": "She pointed past a bell.", "image_prompt": "library the glass shelf reflects a bell"},
        ]}
        planned = plan(story, animation=True)["shots"]
        self.assertEqual(planned[0]["effect"], "sibling_hush")
        self.assertEqual((planned[1]["effect"],planned[1]["prop"],planned[1]["pose"]),
                         ("dock_bell_warning","bell","point"))
        self.assertNotEqual(planned[2].get("effect"),"dock_bell_warning")

    def test_opening_rule_and_absence_get_authored_visual_anchors(self):
        story = {"scenes": [
            {"line": "At sixteen we choose a world.", "image_prompt": "house a birthday candle glows before two gold and blue doors"},
            {"line": "She stopped waking up.", "image_prompt": "house her red scarf lies on the empty winter bed"},
        ]}
        planned = plan(story, animation=True)["shots"]
        self.assertEqual([x["effect"] for x in planned], ["door_birthday","sleep_absence"])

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
