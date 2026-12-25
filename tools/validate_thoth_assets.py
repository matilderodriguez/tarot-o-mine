"""Validate locally supplied Thoth artwork without downloading or modifying it."""
import sys
from pathlib import Path
from hashlib import sha256
import json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from card_art import CARD_FILES
from ai_reading import deck_display_name

def validate():
    root = ROOT / "static" / "thoth"
    entries, errors, hashes = [], [], {}
    for card, filename in CARD_FILES.items():
        path = root / (Path(filename).stem + ".webp")
        label = deck_display_name(card, "Thoth")
        entry = {"card": card, "thoth": label, "file": path.name}
        if not path.is_file():
            errors.append(f"Missing: {path.name} ({label})")
        else:
            data = path.read_bytes()
            if len(data) < 16 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
                errors.append(f"Invalid WebP: {path.name}")
            digest = sha256(data).hexdigest()
            if digest in hashes:
                errors.append(f"Duplicate artwork: {path.name} and {hashes[digest]}")
            hashes[digest] = path.name
            entry["sha256"] = digest
        entries.append(entry)
    return {"expected": len(CARD_FILES), "present": sum("sha256" in e for e in entries),
            "errors": errors, "cards": entries,
            "scope": "File presence, header and duplicate checks only; visual identity and rights require independent review."}

if __name__ == "__main__":
    report = validate()
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(bool(report["errors"]))
