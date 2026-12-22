import unittest

from narration_pacing import bounds


class NarrationPacingTests(unittest.TestCase):
    def test_edges_but_no_internal_pause_is_cut(self):
        self.assertEqual(
            bounds("silence_start: 0\nsilence_end: 0.18\n"
                   "silence_start: 0.8\nsilence_end: 1.2\n"
                   "silence_start: 2.2\nsilence_end: 2.7", 2.7),
            (0.09999999999999999, 2.29),
        )

    def test_preserves_internal_only_and_invalid_evidence(self):
        for log in ("", "silence_start: 0.8\nsilence_end: 1.2", "silence_start: 0.8",
                    "silence_start: 1.4\nsilence_end: 1.2",
                    "silence_start: 0\nsilence_end: 2.7",
                    "silence_start: 0\nsilence_end: 1.2"):
            self.assertEqual(bounds(log, 2.7), (0.0, 2.7))


if __name__ == "__main__":
    unittest.main()
