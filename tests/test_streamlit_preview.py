"""Integration tests with real Streamlit widgets; no external API calls."""
import copy
from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"
CODE = "offline-test-access-code-1234567"


def button(at, label):
    return next(b for b in at.button if b.label == label)


class StreamlitPreviewTest(unittest.TestCase):
    def make_app(self, configured=False):
        at = AppTest.from_file(str(APP), default_timeout=15)
        if configured:
            at.secrets["tarot_ai"] = {
                "api_key": "offline-fake-key",
                "model": "offline-mock-model",
                "access_code": CODE,
            }
        at.run()
        self.assertFalse(at.exception)
        return at

    def test_quick_modes_no_api(self):
        for key, size in (("quick_major", 6), ("quick_full", 6), ("quick_five", 15)):
            at = self.make_app()
            with patch("ai_ui.generate_reading") as reading:
                at.button(key=key).click().run()
                self.assertFalse(at.exception)
                self.assertIn("AI interpretation", [h.value for h in at.subheader])
                self.assertTrue(any("not configured" in c.value for c in at.caption))
                session = at.session_state["reading"]
                actual = [x["card"] for x in session["log"] if x["action"] in ("main", "clarifier")]
                self.assertEqual(len(actual), size)
                self.assertEqual(len(set(actual)), size)
                reading.assert_not_called()

    def test_access_denial_and_success_without_redraw(self):
        at = self.make_app(configured=True)
        with patch("ai_ui.generate_reading", return_value="Mock symbolic interpretation.") as reading:
            at.button(key="quick_full").click().run()
            before = copy.deepcopy(at.session_state["reading"])
            self.assertFalse(at.exception)
            reading.assert_not_called()
            next(w for w in at.text_input if w.label == "Private reading access code").set_value("wrong")
            button(at, "Interpret this spread").click().run()
            self.assertFalse(at.exception)
            self.assertTrue(any("Access denied" in e.value for e in at.error))
            reading.assert_not_called()
            next(w for w in at.text_input if w.label == "Private reading access code").set_value(CODE)
            button(at, "Interpret this spread").click().run()
            self.assertFalse(at.exception)
            reading.assert_called_once()
            self.assertEqual(before, at.session_state["reading"])
            self.assertTrue(any("Mock symbolic interpretation." in m.value for m in at.markdown))
            # Repeated widget rerun does not call the API.
            at.run()
            self.assertFalse(at.exception)
            reading.assert_called_once()
            # Changing language hides stale text without redrawing or calling.
            at.radio(key="tarot_ai_language").set_value("English").run()
            self.assertFalse(at.exception)
            self.assertEqual(before, at.session_state["reading"])
            self.assertFalse(any("Mock symbolic interpretation." in m.value for m in at.markdown))
            reading.assert_called_once()

    def test_interactive_pending_and_reveal(self):
        at = self.make_app()
        button(at, "Shuffle & Cut").click().run()
        self.assertFalse(at.exception)
        self.assertNotIn("AI interpretation", [h.value for h in at.subheader])
        button(at, "Reveal card 1").click().run()
        self.assertFalse(at.exception)
        self.assertIn("AI interpretation", [h.value for h in at.subheader])
        self.assertTrue(any("Only the revealed cards" in c.value for c in at.caption))
        self.assertEqual(len(at.session_state["reading"]["questions"][0]["cards"]), 1)


if __name__ == "__main__":
    unittest.main()
