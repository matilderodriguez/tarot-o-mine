import unittest
from engine import DECKS, quick_reading
from ai_reading import deck_display_name, project_reading, as_prompt, fingerprint

class VisualExportTests(unittest.TestCase):
    def test_all_deck_names(self):
        names = DECKS['Full Deck']
        self.assertEqual(len(set(deck_display_name(n, 'Thoth') for n in names)), 78)
        for n in names:
            self.assertEqual(deck_display_name(n, 'Rider–Waite–Smith'), n)
        self.assertEqual(deck_display_name('5 of Swords', 'Thoth'), '5 of Swords — Defeat')
        self.assertEqual(deck_display_name('King of Pentacles', 'Thoth'), 'Prince of Disks')

    def test_projection(self):
        s = quick_reading('Full Deck', 3, 1)
        for tradition in ['Thoth', 'Rider–Waite–Smith']:
            s['artwork_tradition'] = tradition
            p = project_reading(s, 'Spanish')
            self.assertEqual(p['artwork_tradition'], tradition)
            self.assertNotIn('piles', p)
            self.assertNotIn('remaining', p)
            self.assertNotIn('log', p)
            for original, projected in zip(s['questions'][0]['cards'], p['spreads'][0]['cards']):
                self.assertEqual(original['card'], projected['card'])
                self.assertEqual(original['clarifiers'][0]['card'], projected['clarifiers'][0]['card'])
                self.assertEqual(projected['display_name'], deck_display_name(original['card'], tradition))
            self.assertIn('ACTIVE DECK: ' + tradition, as_prompt(p))
            self.assertIn('QUALITY GATE', as_prompt(p))
            self.assertEqual(fingerprint(p), fingerprint(project_reading(s, 'Spanish')))

    def test_engine_comparison_preserves_spread(self):
        from copy import deepcopy
        s = quick_reading('Full Deck', 3, 1)
        for deck in ('Thoth', 'Rider–Waite–Smith'):
            s['artwork_tradition'] = deck
            before = deepcopy(s)
            classic = project_reading(s, 'Spanish', 'v2')
            structural = project_reading(s, 'Spanish', 'v3')
            self.assertEqual(s, before)
            self.assertEqual(classic['spreads'], structural['spreads'])
            self.assertEqual(as_prompt(classic).split('\n\nRevealed spread data (JSON):\n', 1)[0],
                             as_prompt(structural).split('\n\nRevealed spread data (JSON):\n', 1)[0])
            self.assertIn('ACTIVE DECK: ' + deck, as_prompt(structural))
            self.assertNotEqual(fingerprint(classic), fingerprint(structural))
        with self.assertRaises(ValueError):
            project_reading(s, 'Spanish', 'unknown')
