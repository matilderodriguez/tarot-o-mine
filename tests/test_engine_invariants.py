import unittest
from engine import DECKS, quick_reading, export_session, new_session, draw_main, clarify

class EngineInvariants(unittest.TestCase):
    def test_quick_draws(self):
        for kind in DECKS:
            for count, clarifiers in [(3, 1), (5, 0), (1, 2)]:
                for _ in range(20):
                    s = quick_reading(kind, count, clarifiers)
                    cards = [c for m in s['questions'][0]['cards'] for c in [m, *m['clarifiers']]]
                    names = [c['card'] for c in cards]
                    self.assertEqual(len(names), count * (1 + clarifiers))
                    self.assertEqual(len(names), len(set(names)))
                    self.assertTrue(all(c['orientation'] == 'Upright' for c in cards))
                    self.assertTrue(set(names) <= set(s['piles'][s['selected_pile']-1]))
                    self.assertEqual(sum(s['pile_sizes']), len(DECKS[kind]))
                    self.assertTrue(any(e['action'] == 'reshuffle_selected_pile' for e in s['log']))
                    self.assertEqual(len(s['remaining']) + len(names), s['pile_sizes'][s['selected_pile']-1])

    def test_export_preserves_draw_and_deck(self):
        s = quick_reading('Full Deck', 3, 1)
        s['artwork_tradition'] = 'Thoth'
        result = export_session(s)
        self.assertEqual(result['artwork_tradition'], 'Thoth')
        self.assertEqual(result['questions'], s['questions'])
        self.assertNotIn('piles', result)
        self.assertNotIn('remaining', result)
        result['questions'].clear()
        self.assertEqual(len(s['questions']), 1)

    def test_interactive_reserves_main_cards(self):
        s = new_session('Test', 'Major Arcana', 3)
        draw_main(s, 1)
        while len(s['remaining']) > 2:
            clarify(s, 1, 1)
        with self.assertRaises(ValueError):
            clarify(s, 1, 1)
        draw_main(s, 1)
        draw_main(s, 1)
        self.assertEqual(len(s['remaining']), 0)

if __name__ == '__main__':
    unittest.main()
