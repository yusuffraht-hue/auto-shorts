import unittest

from caption_timing import align


class CaptionAlignmentTests(unittest.TestCase):
    def test_keeps_authored_punctuation_and_unknown_names(self):
        heard = [(0.10, .22, "Nova"), (.31, .45, "found"), (.47, .58, "the"),
                 (.60, .70, "glare"), (1.04, 1.21, "first")]
        aligned = align("Nova found the Glair first!", heard, 1.4)
        self.assertEqual([word for _, _, word in aligned], ["Nova", "found", "the", "Glair", "first!"])
        self.assertAlmostEqual(aligned[3][0], .58)
        self.assertAlmostEqual(aligned[3][1], 1.04)

    def test_rejects_unreliable_alignment(self):
        self.assertEqual(align("The clock changed colors", [(0, .25, "clock")], 1.4), [])
