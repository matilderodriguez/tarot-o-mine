import unittest
from ai_reading import project_reading
from golden_dawn import CORRESPONDENCES
from thoth_reference import thoth_reference

class ThothReferenceTests(unittest.TestCase):
    def test_separate_traditions(self):
        for card, original, revised in (
            ("The Emperor", "Heh", "Tzaddi"),
            ("The Star", "Tzaddi", "Heh"),
        ):
            self.assertEqual(CORRESPONDENCES[card]["Hebrew letter"], original)
            self.assertEqual(thoth_reference(card)["correspondences"]["Hebrew letter"], revised)
            for tradition in ("Thoth", "Rider–Waite–Smith"):
                session = {"artwork_tradition": tradition, "questions": [
                    {"id": 1, "question": "", "parent": None, "cards": [
                        {"card": card, "orientation": "Upright", "clarifiers": []}
                    ]}
                ]}
                projected = project_reading(session, "English", "v3")["spreads"][0]["cards"][0]
                self.assertEqual(projected["golden_dawn"]["Hebrew letter"], original)
                self.assertEqual("thoth_reference" in projected, tradition == "Thoth")

    def test_no_invented_revision(self):
        self.assertIsNone(thoth_reference("The Sun"))

if __name__ == "__main__":
    unittest.main()
