"""Import an authorized local Thoth edition using a visually verified manifest."""
import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from card_art import CARD_FILES

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("manifest", type=Path, help="JSON mapping canonical card names to local image filenames")
    parser.add_argument("--rights-confirmed", action="store_true")
    args = parser.parse_args()
    if not args.rights_confirmed:
        parser.error("Confirm permission for the intended use before importing.")
    mapping = json.loads(args.manifest.read_text(encoding="utf-8"))
    if set(mapping) != set(CARD_FILES) or len(set(mapping.values())) != 78:
        parser.error("Manifest must map exactly 78 distinct source files to canonical cards.")
    source = args.source.resolve()
    target = ROOT / "static" / "thoth"
    with TemporaryDirectory() as tmp:
        staging = Path(tmp)
        for card, filename in mapping.items():
            path = (source / filename).resolve()
            if not path.is_relative_to(source) or not path.is_file():
                raise ValueError(f"Invalid source: {filename}")
            with Image.open(path) as image:
                image = ImageOps.exif_transpose(image).convert("RGB")
                if image.height <= image.width:
                    raise ValueError(f"Expected portrait card: {filename}")
                image.thumbnail((1000, 1600))
                image.save(staging / (Path(CARD_FILES[card]).stem + ".webp"), "WEBP", quality=90)
        target.mkdir(parents=True, exist_ok=True)
        if any((target / p.name).exists() for p in staging.iterdir()):
            raise FileExistsError("Existing artwork would be overwritten; back it up first.")
        for path in staging.iterdir():
            (target / path.name).write_bytes(path.read_bytes())
    print("Imported 78 cards. Run tools/validate_thoth_assets.py next.")

if __name__ == "__main__":
    main()
