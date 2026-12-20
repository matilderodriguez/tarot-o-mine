"""Regression tests for the two distinct extraction procedures."""
import unittest
from unittest.mock import patch

from engine import (DECKS, add_other_piles, add_question, clarify, draw_main,
                    export_session, new_session, pending, quick_reading, select_pile)


class EngineTest(unittest.TestCase):
    def test_quick_presets_keep_original_cut_and_draw_order(self):
        for kind, count, clarifiers in [('Major Arcana', 3, 1),
                                       ('Full Deck', 3, 1), ('Full Deck', 5, 2)]:
            with self.subTest(kind=kind, count=count):
                # Returning the last valid index makes both shuffles identities,
                # maximizes the first cut and chooses the third pile.
                with patch('engine.secrets.randbelow', side_effect=lambda n: n - 1) as rng:
                    session = quick_reading(kind, count, clarifiers, '  A question?  ')
                n = len(DECKS[kind])
                size = count * (1 + clarifiers)
                self.assertEqual(session['pile_sizes'], [n - 2 * size, size, size])
                self.assertEqual(session['selected_pile'], 3)
                expected_limits = list(range(n, 1, -1)) + [n - 3 * size + 1, 1, 3]
                self.assertEqual([c.args[0] for c in rng.call_args_list],
                                 expected_limits + list(range(size, 1, -1)))
                spread = session['questions'][0]
                self.assertEqual(spread['question'], 'A question?')
                ordered = DECKS[kind][-size:][::-1]
                for pos, main in enumerate(spread['cards']):
                    group = [main, *main['clarifiers']]
                    self.assertEqual(len(group), 1 + clarifiers)
                    self.assertEqual([c['card'] for c in group],
                                     ordered[pos * len(group):(pos+1) * len(group)])
                    self.assertTrue(all(c['orientation'] == 'Upright' for c in group))

    def test_interactive_cut_reservations_followup_and_export(self):
        with patch('engine.secrets.randbelow', side_effect=lambda n: n - 1), \
             patch('engine.secrets.choice', side_effect=lambda choices: choices[0]):
            session = new_session('Initial', 'Major Arcana', 6, random_pile=False)
        self.assertEqual(session['pile_sizes'], [6, 6, 10])
        self.assertIsNone(session['selected_pile'])
        with self.assertRaises(ValueError):
            select_pile(session, 3)
        select_pile(session, 0)
        with self.assertRaises(ValueError):
            select_pile(session, 1)
        self.assertEqual(draw_main(session, 1)['card'], DECKS['Major Arcana'][0])
        self.assertEqual(pending(session), 5)
        with self.assertRaises(ValueError):
            clarify(session, 1, 1)
        with self.assertRaises(ValueError):
            add_question(session, 'Too soon', 1, 1)
        add_other_piles(session)
        self.assertEqual(clarify(session, 1, 1, 'Why?')['question'], 'Why?')
        for _ in range(5):
            draw_main(session, 1)
        add_question(session, 'Then?', len(session['remaining']), 1)
        reserved = set(session['remaining'])
        exported = export_session(session)
        self.assertFalse({'piles', 'remaining'} & exported.keys())
        self.assertFalse(any(c in str(exported) for c in reserved))
        self.assertEqual(exported['questions'][1]['parent'], 1)
        for _ in range(len(session['remaining'])):
            self.assertEqual(draw_main(session, 2)['orientation'], 'Upright')
        with self.assertRaises(ValueError):
            clarify(session, 2, 1)
        self.assertEqual(len(exported['questions'][1]['cards']), 0)
