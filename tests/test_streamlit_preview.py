"""Integration tests with real Streamlit widget state and offline interpretation."""
import copy
from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / 'app.py'


def button(at, label):
    return next(b for b in at.button if b.label == label)


class StreamlitPreviewTest(unittest.TestCase):
    def make_app(self):
        at = AppTest.from_file(str(APP), default_timeout=15)
        at.secrets['tarot_ai'] = {
            'api_key': 'offline-fake-key', 'model': 'offline-mock-model',
            'access_code': 'offline-test-access-code-1234567',
        }
        at.run()
        self.assertFalse(at.exception)
        return at

    def test_hermathena_default_and_explicit_choice(self):
        at = self.make_app()
        at.button(key='quick_full').click().run()
        button(at, 'Open Hermathena').click().run()
        self.assertEqual(at.radio(key='hermathena_engine_widget').value, 'v3')
        at.radio(key='hermathena_engine_widget').set_value('v2').run()
        button(at, 'Back to reading').click().run()
        button(at, 'Open Hermathena').click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.radio(key='hermathena_engine_widget').value, 'v2')

    def test_quick_presets_use_question_prior_to_draw(self):
        for key, size in (('quick_major', 6), ('quick_full', 6), ('quick_five', 15)):
            with self.subTest(key=key):
                at = self.make_app()
                at.text_input(key='question').set_value('  What is changing?  ')
                at.button(key=key).click().run()
                self.assertFalse(at.exception)
                session = at.session_state['reading']
                self.assertEqual(session['questions'][0]['question'], 'What is changing?')
                cards = [x['card'] for x in session['log'] if x['action'] in ('main', 'clarifier')]
                self.assertEqual(len(cards), size)
                self.assertEqual(len(set(cards)), size)

    def test_offline_views_reset_history_and_immutable_context(self):
        at = self.make_app()
        with patch('ai_reading.generate_reading') as api:
            at.button(key='quick_full').click().run()
            before = copy.deepcopy(at.session_state['reading'])
            self.assertEqual(before['questions'][0]['question'], '')
            button(at, 'Open Hermathena').click().run()
            self.assertFalse(at.exception)
            self.assertEqual(at.radio(key='tarot_ai_language').value, 'English')
            at.text_area[0].set_value('  Original interpretation.\n')
            at.button('FormSubmitter:save_original-Save original').click().run()
            frozen = copy.deepcopy(at.session_state['context_snapshot'])
            self.assertEqual(frozen['original'], '  Original interpretation.\n')
            at.text_area[0].set_value('More information').run()
            at.radio(key='tarot_ai_language').set_value('Spanish').run()
            self.assertEqual(at.session_state['context_snapshot'], frozen)
            button(at, 'Back to reading').click().run()
            button(at, 'Open Hermathena').click().run()
            self.assertEqual(at.radio(key='tarot_ai_language').value, 'Spanish')
            self.assertEqual(at.session_state['context_snapshot'], frozen)
            self.assertEqual(at.session_state['reading'], before)
            api.assert_not_called()
            at.button(key='brand').click().run()
            self.assertIsNone(at.session_state['reading'])
            self.assertEqual(at.text_input(key='question').value, '')
            self.assertEqual(len(at.session_state['history']), 1)
            self.assertNotIn('remaining', at.session_state['history'][0])

    def test_foundations_selector_lists_all_revealed_card_roles(self):
        at = self.make_app()
        at.button(key='quick_five').click().run()
        button(at, 'Open Hermathena').click().run()
        selector = at.selectbox(key='foundation_card')
        self.assertEqual(len(selector.options), 15)
        self.assertIn('01 Main', selector.options[0])
        self.assertIn('01 Clarifier 1', selector.options[1])
        self.assertIn('01 Clarifier 2', selector.options[2])
        selected = selector.options[2]
        selector.set_value(selected).run()
        self.assertFalse(at.exception)
        self.assertEqual(at.selectbox(key='foundation_card').value, selected)

    def test_interactive_pending_and_reveal(self):
        at = self.make_app()
        at.text_input(key='question').set_value('What should I consider?')
        button(at, 'Interactive Reading').click().run()
        at.radio[0].set_value('Minor Arcana').run()
        self.assertEqual(at.text_area(key='setup_question').value, 'What should I consider?')
        at.radio[1].set_value('Manual')
        button(at, 'Shuffle & Cut').click().run()
        self.assertFalse(at.exception)
        at.button(key='pile0').click().run()
        self.assertNotIn('Open Hermathena', [b.label for b in at.button])
        at.button(key='main1').click().run()
        self.assertFalse(at.exception)
        self.assertIn('Open Hermathena', [b.label for b in at.button])
        spread = at.session_state['reading']['questions'][0]
        self.assertEqual(spread['question'], 'What should I consider?')
        self.assertEqual(len(spread['cards']), 1)
        next(field for field in at.text_input if field.label == 'Clarifier question (optional)').set_value('What helps?')
        button(at, 'Add clarifier').click().run()
        clarifiers = at.session_state['reading']['questions'][0]['cards'][0]['clarifiers']
        self.assertEqual(len(clarifiers), 1)
        self.assertEqual(clarifiers[0]['question'], 'What helps?')
        at.button(key='all1').click().run()
        self.assertEqual(len(at.session_state['reading']['questions'][0]['cards']), 3)

    def test_thoth_selection_survives_reading_navigation(self):
        at = self.make_app()
        at.radio(key='deck_selector').set_value('Thoth').run()
        at.button(key='quick_full').click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state['reading']['artwork_tradition'], 'Thoth')
        before = copy.deepcopy(at.session_state['reading'])
        button(at, 'Open Hermathena').click().run()
        self.assertFalse(at.exception)
        button(at, 'Back to reading').click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state['reading'], before)

    def test_structural_panel_preserves_native_reading(self):
        for tradition in ('Rider–Waite–Smith', 'Thoth'):
            for mode in ('quick_major', 'quick_full', 'quick_five', 'interactive'):
                with self.subTest(tradition=tradition, mode=mode):
                    at = self.make_app()
                    at.radio(key='deck_selector').set_value(tradition).run()
                    if mode == 'interactive':
                        button(at, 'Interactive Reading').click().run()
                        at.radio[0].set_value('Minor Arcana').run()
                        at.radio[1].set_value('Manual')
                        button(at, 'Shuffle & Cut').click().run()
                        at.button(key='pile0').click().run()
                        at.button(key='main1').click().run()
                        button(at, 'Add clarifier').click().run()
                    else:
                        at.button(key=mode).click().run()
                    before = copy.deepcopy(at.session_state['reading'])
                    button(at, 'Open Hermathena').click().run()
                    at.radio(key='hermathena_engine_widget').set_value('v3').run()
                    at.toggle(key='show_structural_analysis').set_value(True).run()
                    self.assertFalse(at.exception)
                    self.assertTrue(at.dataframe)
                    self.assertEqual(at.session_state['reading'], before)
                    button(at, 'Back to reading').click().run()
                    self.assertFalse(at.exception)
                    self.assertEqual(at.session_state['reading'], before)
