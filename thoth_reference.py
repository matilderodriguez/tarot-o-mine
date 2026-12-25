"""Limited Thoth-specific reference overlay; never overwrite Book T."""
SOURCE = {
    "author": "Aleister Crowley",
    "work": "The Book of Thoth (1944)",
    "sections": ["IV. The Emperor", "XVII. The Star"],
}
REVISIONS = {
    "The Emperor": {"Hebrew letter": "Tzaddi", "Zodiac sign": "Aries"},
    "The Star": {"Hebrew letter": "Heh", "Zodiac sign": "Aquarius"},
}

def thoth_reference(card):
    if card not in REVISIONS:
        return None
    return {"tradition": "Thoth", "scope": "Hebrew-letter revision only",
            "correspondences": dict(REVISIONS[card]), "source": dict(SOURCE)}
