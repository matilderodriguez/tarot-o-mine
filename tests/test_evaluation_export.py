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

    def test_linked_questions_and_multiple_clarifiers(self):
        session = fixture("Rider–Waite–Smith", "¿Qué sucede?", [
            ("The Fool", "4 of Pentacles")])
        main = session["questions"][0]["cards"][0]
        main["clarifiers"][0]["question"] = "¿Qué limita?"
        main["clarifiers"].append(dict(card="The Hermit", orientation="Upright",
                                       question="¿Qué cambia?"))
        session["questions"].append(dict(id=2, parent=1, question="¿Y después?",
            cards=[dict(card="2 of Wands", orientation="Upright", clarifiers=[])]))
        for engine in ("v2", "v3"):
            payload = project_reading(session, "Spanish", engine)
            first, second = payload["spreads"]
            self.assertEqual(second["related_to"], 1)
            self.assertEqual([c["question"] for c in first["cards"][0]["clarifiers"]],
                             ["¿Qué limita?", "¿Qué cambia?"])
            self.assertEqual([c["clarifier_number"] for c in first["cards"][0]["clarifiers"]], [1, 2])

    def test_cli_writes_all_prompt_and_json_pairs(self):
        import json
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from hermathena.export_evaluation import main
        with tempfile.TemporaryDirectory() as directory:
            with patch("sys.argv", ["export_evaluation", directory]):
                main()
            files = list(Path(directory).iterdir())
            self.assertEqual(len(files), 4 * len(CASES))
            for path in Path(directory).glob("*.json"):
                payload = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(path.with_suffix(".txt").read_text(encoding="utf-8"),
                                 as_prompt(payload))
