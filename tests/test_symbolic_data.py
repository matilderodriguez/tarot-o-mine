import json
from pathlib import Path
import re
import unittest
import unicodedata

from ai_reading import comparison_prompt, pattern_hints, project_reading
from engine import DECKS
from golden_dawn import CORRESPONDENCES, SOURCES, sign_attribution


class SymbolicDataTest(unittest.TestCase):
    def test_all_titles_and_pip_decans_against_printed_edition_fixture(self):
        fixture = json.loads((Path(__file__).parent / 'fixtures/book_t_titles.json').read_text())
        self.assertEqual(fixture['source'], SOURCES['Book T']['transcription'])
        self.assertEqual(set(fixture['cards']), set(DECKS['Full Deck']))
        self.assertEqual(set(CORRESPONDENCES), set(fixture['cards']))

        def normalized(title):
            bare = ''.join(c for c in unicodedata.normalize('NFD', title.casefold())
                           if not unicodedata.combining(c))
            return re.sub(r'[^a-z]+', '', bare.replace('αιθηρ', 'aethyr'))

        for card, expected in fixture['cards'].items():
            with self.subTest(card=card):
                actual = CORRESPONDENCES[card]
                self.assertEqual(normalized(actual['Golden Dawn']), normalized(expected['book_t_title']))
                if 'planet' in expected:
                    self.assertEqual(actual['Direct planet'], expected['planet'])
                    self.assertEqual(actual['Zodiac sign'], expected['sign'])
                    start = ((int(card.split()[0]) - 2) % 3) * 10
                    self.assertEqual(actual['Decan degrees'], [start, start + 10])
                if 'hebrew' in expected:
                    self.assertEqual(actual['Hebrew character'], expected['hebrew'])

    def test_facsimile_variants_and_glyphs(self):
        # The Equinox I(8), printed pp. 147–152.
        self.assertIn('Lighting', CORRESPONDENCES['Knight of Wands']['Book T title table variant'])
        self.assertIn('Lightning', CORRESPONDENCES['Knight of Wands']['Golden Dawn'])
        self.assertIn('the Wind and', CORRESPONDENCES['Knight of Swords']['Book T title table variant'])
        self.assertEqual(CORRESPONDENCES['Ace of Cups']['Book T title table variant'],
                         'The Root of the Powers of Water')
        self.assertEqual(CORRESPONDENCES['Strength']['Book T printed key'], '11. Fortitude')
        self.assertEqual(CORRESPONDENCES['Justice']['Book T printed key'], '8. Justice')
        self.assertEqual(CORRESPONDENCES['The Hanged Man']['Element'], 'Water')
        self.assertEqual(CORRESPONDENCES['Judgement']['Attribution'], 'Spirit and Fire')
        self.assertEqual(CORRESPONDENCES['The World']['Attribution'], 'Earth and Saturn')

    def test_dignities_from_tetrabiblos_and_opposed_domicile(self):
        cases = {
            ('Aries', 'Mars'): ['domicile'],
            ('Capricorn', 'Mars'): ['exaltation'],
            ('Taurus', 'Mars'): ['detriment'],
            ('Cancer', 'Mars'): ['fall'],
            ('Pisces', 'Mercury'): ['detriment', 'fall'],
            ('Virgo', 'Mercury'): ['domicile', 'exaltation'],
            ('Aquarius', 'Venus'): [],
        }
        for (sign, planet), expected in cases.items():
            with self.subTest(sign=sign, planet=planet):
                self.assertEqual(sign_attribution(sign, planet)['Traditional sign dignities'], expected)
        self.assertEqual(CORRESPONDENCES['The Emperor']['Traditional sign ruler'], 'Mars')
        self.assertNotIn('Direct planet', CORRESPONDENCES['The Emperor'])

    def test_court_chapter_spans_and_printed_world_variant(self):
        # The Equinox I(8), Book T, chapters V–XX. RWS labels in chapter order.
        expected = (
            ('Knight of Wands', 'Scorpio', 'Sagittarius'),
            ('Queen of Wands', 'Pisces', 'Aries'),
            ('King of Wands', 'Cancer', 'Leo'),
            ('Knight of Cups', 'Aquarius', 'Pisces'),
            ('Queen of Cups', 'Gemini', 'Cancer'),
            ('King of Cups', 'Libra', 'Scorpio'),
            ('Knight of Swords', 'Taurus', 'Gemini'),
            ('Queen of Swords', 'Virgo', 'Libra'),
            ('King of Swords', 'Capricorn', 'Aquarius'),
            ('Knight of Pentacles', 'Leo', 'Virgo'),
            ('Queen of Pentacles', 'Sagittarius', 'Capricorn'),
            ('King of Pentacles', 'Aries', 'Taurus'),
        )
        self.assertEqual(len([v for v in CORRESPONDENCES.values() if 'Book T zodiac span' in v]), 12)
        for card, start, end in expected:
            with self.subTest(card=card):
                self.assertEqual(CORRESPONDENCES[card]['Book T zodiac span'], {
                    'start': {'sign': start, 'degree': 20},
                    'end': {'sign': end, 'degree': 20},
                })
        for suit in ('Wands', 'Cups', 'Swords', 'Pentacles'):
            page = CORRESPONDENCES[f'Page of {suit}']
            self.assertIn('North Pole', page['Book T celestial region'])
            self.assertNotIn('Book T zodiac span', page)
        self.assertIn('Vau', CORRESPONDENCES['10 of Wands']['Source note'])

    def test_projected_hints_exclude_hidden_and_comparison_preserves_original(self):
        session = {'remaining': ['The Moon'], 'questions': [
            dict(id=1, question='', parent=None, count=2, cards=[
                dict(card='2 of Wands', orientation='Upright', clarifiers=[
                    dict(card='9 of Swords', orientation='Upright', question='Why?')])])]}
        payload = project_reading(session, 'English')
        self.assertEqual(payload['pattern_hints']['Direct planet'], {'Mars': 2})
        self.assertEqual(pattern_hints([]), {})
        self.assertEqual(payload['spreads'][0]['cards'][0]['clarifiers'][0]['clarifier_number'], 1)
        frozen = dict(prompt='The original spread', original='  Original response\n', language='English')
        comparison = comparison_prompt(frozen, 'New context')
        self.assertIn('New context', comparison)
        self.assertEqual(frozen['original'], '  Original response\n')
        self.assertNotIn('The Moon', str(payload))
