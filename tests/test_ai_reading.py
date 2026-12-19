import copy
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from golden_dawn import CORRESPONDENCES
from ai_reading import project_reading, fingerprint, generate_reading


class ReadingTest(unittest.TestCase):
    def setUp(self):
        self.session = {
            'id': 'private-id', 'remaining': ['The Moon'], 'piles': [['The Star']],
            'log': ['private-log'], 'questions': [
                {'id': 1, 'question': 'Work?', 'parent': None, 'count': 2,
                 'cards': [{'card': '7 of Cups', 'orientation': 'Reversed',
                            'clarifiers': [{'card': 'The High Priestess',
                                            'orientation': 'Upright', 'question': 'Why?'}]}]},
                {'id': 2, 'question': 'Pending', 'parent': 1, 'count': 1, 'cards': []}
            ]
        }

    def test_metadata(self):
        self.assertEqual(len(CORRESPONDENCES), 78)
        self.assertEqual(CORRESPONDENCES['7 of Cups']['Astrological attribution'], 'Venus in Scorpio')

    def test_projection(self):
        original = copy.deepcopy(self.session)
        payload = project_reading(self.session, 'Spanish')
        self.assertEqual(original, self.session)
        self.assertEqual(len(payload['spreads']), 1)
        self.assertEqual(payload['spreads'][0]['cards'][0]['orientation'], 'Reversed')
        self.assertEqual(payload['spreads'][0]['cards'][0]['clarifiers'][0]['question'], 'Why?')
        self.assertNotIn('private-id', str(payload))
        self.assertNotIn('private-log', str(payload))
        self.assertNotIn('The Moon', str(payload))
        self.assertNotIn('The Star', str(payload))
        self.assertNotIn('Pending', str(payload))

    def test_fingerprint_changes(self):
        old = fingerprint(project_reading(self.session, 'Spanish'))
        self.assertNotEqual(old, fingerprint(project_reading(self.session, 'English')))
        self.session['questions'][0]['question'] = 'Different'
        self.assertNotEqual(old, fingerprint(project_reading(self.session, 'Spanish')))

    def test_api_mock(self):
        payload = project_reading(self.session, 'English')
        client = Mock()
        factory = Mock(return_value=client)
        client.responses.create.return_value = SimpleNamespace(status='completed', output_text='A reading.')
        self.assertEqual(generate_reading(payload, 'fake', 'mock', factory), 'A reading.')
        kwargs = client.responses.create.call_args.kwargs
        self.assertFalse(kwargs['store'])
        self.assertEqual(kwargs['max_output_tokens'], 3500)
        self.assertNotIn('fake', kwargs['input'])
        self.assertEqual(factory.call_args.kwargs['max_retries'], 0)

    def test_incomplete(self):
        client = Mock()
        client.responses.create.return_value = SimpleNamespace(status='incomplete', output_text='Partial')
        with self.assertRaises(ValueError):
            generate_reading(project_reading(self.session, 'English'), 'fake', 'mock', Mock(return_value=client))


if __name__ == '__main__':
    unittest.main()
