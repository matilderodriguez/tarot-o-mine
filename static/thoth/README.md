# Optional Thoth artwork

Only add artwork that you have permission to distribute publicly. Supply WebP files using the canonical filenames defined by `card_art.CARD_FILES` (replace the extension with `.webp`). Missing images retain the symbolic Thoth label; Rider–Waite artwork is never substituted. The canonical filenames identify cards independently of the selected display tradition.


## Validation
Run `python tools/validate_thoth_assets.py` from the repository root. Use one authorized edition, match each image to the reported Thoth display identity, and record permission for public display and redistribution. Internal Knight maps to Thoth Knight; internal King maps to Thoth Prince. The validator checks file presence, WebP signatures and exact duplicates, not visual identity or rights.
