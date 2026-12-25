"""Export synthetic evaluation prompts without drawing cards or calling an API.

Run from repository root: python -m hermathena.export_evaluation OUTPUT_DIR
Run on each revision in separate output directories.
"""
import argparse
import json
from pathlib import Path
from ai_reading import project_reading, as_prompt

CASES = {
    "E": ("Rider–Waite–Smith", "¿Qué relación simbólica existe entre la imagen pública y el contenido?", [
        ("The Tower", "5 of Swords"), ("The Empress", "3 of Pentacles"),
        ("8 of Cups", "9 of Swords")]),
    "F": ("Rider–Waite–Smith", "¿Qué tensión expresa esta configuración?", [
        ("Ace of Wands", "10 of Swords"), ("The Sun", "The High Priestess"),
        ("The World", "The Devil")]),
    "A": ("Rider–Waite–Smith", "¿Qué tensión expresa esta situación?", [
        ("3 of Swords", "4 of Swords"), ("6 of Swords", "Ace of Cups"),
        ("7 of Swords", "Page of Wands")]),
    "C": ("Thoth", "¿Cuál es la tensión central?", [
        ("The Emperor", "5 of Cups"), ("The Star", "8 of Pentacles"),
        ("The Magician", "2 of Swords")]),
    "D": ("Rider–Waite–Smith", "¿Qué debería comprender de esta situación?", [
        ("The Fool", "4 of Pentacles"), ("9 of Cups", "Queen of Swords"),
        ("The Hermit", "2 of Wands")]),
}

def fixture(deck, question, pairs):
    cards = []
    for main, clarifier in pairs:
        cards.append(dict(card=main, orientation="Upright", clarifiers=[
            dict(card=clarifier, orientation="Upright")]))
    return dict(artwork_tradition=deck, questions=[
        dict(id=1, question=question, parent=None, cards=cards)])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for case, (deck, question, pairs) in CASES.items():
        session = fixture(deck, question, pairs)
        for engine in ("v2", "v3"):
            payload = project_reading(session, "Spanish", engine)
            stem = args.output / f"{case}-{engine}"
            stem.with_suffix(".json").write_text(
                json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            stem.with_suffix(".txt").write_text(as_prompt(payload), encoding="utf-8")

if __name__ == "__main__":
    main()
