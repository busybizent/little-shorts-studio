import unittest
from lipsync import convert

class LipSyncTests(unittest.TestCase):
    def test_silence_uses_rest_shape(self):
        frames = convert({"mouthCues": []}, 12, 3)
        self.assertEqual([f["cue"] for f in frames], ["X", "X", "X"])
        self.assertTrue(all(f["opening"] < 0.03 for f in frames))

    def test_cues_are_sampled_at_frame_centres(self):
        doc = {"mouthCues": [
            {"start": 0.0, "end": 0.09, "value": "A"},
            {"start": 0.09, "end": 0.25, "value": "D"},
        ]}
        frames = convert(doc, 12, 3)
        self.assertEqual([f["cue"] for f in frames], ["A", "D", "X"])

    def test_unknown_shape_fails_loudly(self):
        with self.assertRaises(ValueError):
            convert({"mouthCues": [{"start": 0, "end": 1, "value": "Z"}]}, 12, 1)

if __name__ == "__main__":
    unittest.main()
