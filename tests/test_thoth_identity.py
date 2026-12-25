import unittest
from card_art import CARD_FILES
from ai_reading import deck_display_name
from golden_dawn import CORRESPONDENCES
from pathlib import Path

class ThothIdentityTests(unittest.TestCase):
    def test_courts(self):
        for suit in ("Wands", "Cups", "Swords", "Pentacles"):
            for rank, label, element in (("Page", "Princess", "Earth"),
                    ("Knight", "Knight", "Fire"), ("Queen", "Queen", "Water"),
                    ("King", "Prince", "Air")):
                card = f"{rank} of {suit}"
                self.assertEqual(deck_display_name(card, "Thoth"),
                    f"{label} of {'Disks' if suit == 'Pentacles' else suit}")
                self.assertEqual(CORRESPONDENCES[card]["Court subelement"], element)
                self.assertEqual(deck_display_name(card, "Rider–Waite–Smith"), card)

    def test_unique_artwork_paths(self):
        self.assertEqual(len(CARD_FILES), 78)
        self.assertEqual(len({Path(v).stem + ".webp" for v in CARD_FILES.values()}), 78)

if __name__ == "__main__":
    unittest.main()
