import unittest
from ai_reading import project_reading, as_prompt
from hermathena.export_evaluation import CASES, fixture

class EvaluationExportTest(unittest.TestCase):
    def test_all_fixtures(self):
        for case, (deck, question, pairs) in CASES.items():
            with self.subTest(case=case):
                session = fixture(deck, question, pairs)
                v2 = project_reading(session, "Spanish", "v2")
                v3 = project_reading(session, "Spanish", "v3")
                self.assertEqual(v2["spreads"], v3["spreads"])
                self.assertEqual(v2["spreads"][0]["question"], question)
                self.assertEqual(len(v2["spreads"][0]["cards"]), 3)
                for payload in (v2, v3):
                    self.assertIn(question, as_prompt(payload))
                    self.assertIn("QUALITY GATE", as_prompt(payload))
