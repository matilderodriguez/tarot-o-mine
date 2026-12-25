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

    def test_export_identity(self):
        raw=fixture()
        ids=[load(json.dumps(p),CORRESPONDENCES)["id"] for p in (raw,project_reading(raw,"English","v3"),project_reading(raw,"Spanish","v2"))]
        self.assertEqual(len(set(ids)),1)
    def test_reciprocal_role_exchange(self):
        raw=fixture()
        raw["questions"][0]["cards"][1]={"card":"Ace of Swords","orientation":"Upright","clarifiers":[{"card":"Ace of Wands","orientation":"Upright"}]}
        s=load(json.dumps(raw),CORRESPONDENCES)
        patterns=analyze([s])["patterns"]
        exchange=next(p for p in patterns if p["kind"]=="reciprocal role exchange")
        self.assertTrue(all(e["left"] and e["right"] for e in exchange["evidence"]))
        self.assertTrue(all(n["orientation"]=="Upright" for n in s["nodes"]))
    def test_no_reciprocal_exchange_without_two_directions(self):
        s=load(json.dumps(fixture()),CORRESPONDENCES)
        self.assertFalse(any(p["kind"]=="reciprocal role exchange" for p in analyze([s])["patterns"]))

    def test_planetary_cross_attribution(self):
        raw=fixture()
        raw["questions"][0]["cards"]=[
            {"card":"The Magician","orientation":"Upright","clarifiers":[]},
            {"card":"The Lovers","orientation":"Upright","clarifiers":[]}]
        s=load(json.dumps(raw),CORRESPONDENCES)
        edges=analyze([s])["edges"]
        cross=next(e for e in edges if e["kind"]=="planetary cross-attribution")
        self.assertTrue(any(v["value"]=="Mercury" and v["left_role"]=="major planet" and v["right_role"]=="Traditional sign ruler" for v in cross["evidence"]))
        self.assertFalse(any(v.get("attribute")=="Planet across attribution roles" for e in edges if e["kind"]=="recurrence" for v in e["evidence"]))


    def test_adjacent_decan_invariance(self):
        raw=fixture()
        def card(name, clarifiers=()):
            return dict(card=name,orientation="Upright",clarifiers=[dict(card=c,orientation="Upright") for c in clarifiers])
        raw["questions"][0]["cards"]=[card("3 of Swords",["4 of Swords"]),card("6 of Swords"),card("7 of Swords")]
        s=load(json.dumps(raw),CORRESPONDENCES)
        patterns=[p for p in analyze([s])["patterns"] if p["kind"]=="adjacent decan analogy"]
        self.assertEqual(len(patterns),1)
        evidence=patterns[0]["evidence"][0]
        self.assertEqual(evidence["left"]["roles"],["main","clarifier"])
        self.assertEqual(evidence["right"]["roles"],["main","main"])
        self.assertEqual(len(set(evidence["left"]["cards"]+evidence["right"]["cards"])),4)
        raw["questions"][0]["cards"][2]=card("8 of Swords")
        s=load(json.dumps(raw),CORRESPONDENCES)
        self.assertFalse(any(p["kind"]=="adjacent decan analogy" for p in analyze([s])["patterns"]))


    def test_computed_candidates_are_v3_only(self):
        raw=fixture()
        def card(name, clarifiers=()):
            return dict(card=name,orientation="Upright",clarifiers=[dict(card=c,orientation="Upright") for c in clarifiers])
        raw["questions"][0]["cards"]=[card("3 of Swords",["4 of Swords"]),card("6 of Swords"),card("7 of Swords")]
        v2=project_reading(raw,"English","v2")
        v3=project_reading(raw,"English","v3")
        self.assertNotIn("computed_relational_candidates",v2)
        self.assertEqual(v2["spreads"],v3["spreads"])
        result=v3["computed_relational_candidates"]
        self.assertEqual(result["total"],1)
        self.assertFalse(result["truncated"])
        self.assertEqual(result["candidates"][0]["left"][1]["clarifier_number"],1)
        self.assertEqual(result["candidates"][0]["right"][1]["position"],3)
        self.assertNotIn("test-session",json.dumps(result))
        self.assertEqual(result,project_reading(raw,"Spanish","v3")["computed_relational_candidates"])


    def test_partial_analogy_requires_both_roles(self):
        raw=fixture()
        def card(name, clarifier):
            return dict(card=name,orientation="Upright",clarifiers=[dict(card=clarifier,orientation="Upright")])
        raw["questions"][0]["cards"]=[card("3 of Swords","Ace of Cups"),card("6 of Swords","Page of Wands")]
        result=analyze([load(json.dumps(raw),CORRESPONDENCES)])
        self.assertTrue(any(e["kind"]=="recurrence" for e in result["edges"]))
        self.assertFalse(any(p["kind"]=="partial analogy" for p in result["patterns"]))
        raw["questions"][0]["cards"][1]=card("6 of Swords","2 of Cups")
        result=analyze([load(json.dumps(raw),CORRESPONDENCES)])
        self.assertTrue(any(p["kind"]=="partial analogy" for p in result["patterns"]))


    def test_four_card_graph_preserves_all_witnesses(self):
        from hermathena.integrated import build_relation_graph
        nodes=[dict(id=str(i)) for i in range(4)]
        labels={str(i):str(i) for i in range(4)}
        edges=[dict(source="0",target="2",kind="adjacent decan analogy",
                    evidence=[dict(left=dict(cards=["0","1"]),right=dict(cards=["2","3"]))])]
        graph=build_relation_graph(nodes,labels,edges)
        for i in range(4):
            self.assertIn(f"relation0 -- n{i} [style=dashed]",graph)
        self.assertFalse(any(line.strip().startswith(("n0 -- n2 ", "n2 -- n0 ")) for line in graph.splitlines()))

if __name__=="__main__":
    unittest.main()
