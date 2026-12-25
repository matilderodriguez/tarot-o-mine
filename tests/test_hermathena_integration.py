import json
import unittest
from golden_dawn import CORRESPONDENCES
from ai_reading import project_reading
from hermathena.mercury import load
from hermathena.pallas import analyze

def fixture(tradition="Rider–Waite–Smith"):
    return {"id":"test-session","artwork_tradition":tradition,"questions":[{"id":1,"question":"Test","parent":None,"count":2,"cards":[{"card":"Ace of Wands","orientation":"Upright","clarifiers":[{"card":"Ace of Swords","orientation":"Upright"}]},{"card":"Ace of Cups","orientation":"Upright","clarifiers":[]}]}]}

class StructuralIntegration(unittest.TestCase):
    def test_native_projection(self):
        payload=project_reading(fixture(),"English","v3")
        s=load(json.dumps(payload),CORRESPONDENCES)
        self.assertEqual(len(s["nodes"]),3)
        self.assertEqual(s["nodes"][1]["role"],"clarifier")
        self.assertEqual(s["nodes"][1]["position"],1)
        self.assertEqual(s["nodes"][1]["ordinal"],1)
    def test_elemental_rules(self):
        s=load(json.dumps(fixture()),CORRESPONDENCES)
        kinds={e["kind"] for e in analyze([s])["edges"]}
        self.assertTrue({"clarification","recurrence","elemental complement","elemental opposition"} <= kinds)
        self.assertNotIn("semantic contradiction",kinds)
    def test_upright_contract(self):
        raw=fixture()
        raw["questions"][0]["cards"][0]["orientation"]="Reversed"
        with self.assertRaises(ValueError):
            load(json.dumps(raw),CORRESPONDENCES)
    def test_thoth_overlay(self):
        raw=fixture("Thoth")
        raw["questions"][0]["cards"][0]["card"]="The Emperor"
        s=load(json.dumps(raw),CORRESPONDENCES)
        n=s["nodes"][0]
        self.assertEqual(n["fields"]["Hebrew letter"]["value"],"Heh")
        self.assertEqual(n["fields"]["Thoth Hebrew letter"]["value"],"Tzaddi")
    def test_deterministic(self):
        s=load(json.dumps(fixture()),CORRESPONDENCES)
        self.assertEqual(analyze([s]),analyze([s]))

if __name__=="__main__":
    unittest.main()
