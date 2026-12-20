"""Golden Dawn Book T (1912), titles and traditional correspondences.
Source: https://tarot.recursive.eco/pages/book-t.html
Court titles follow Book T printed rank labels, not Thoth.
"""

MAJOR_DATA = [
    ("The Fool", "The Spirit of Aethyr", "Aleph", "Air"),
    ("The Magician", "The Magus of Power", "Beth", "Mercury"),
    ("The High Priestess", "The Priestess of the Silver Star", "Gimel", "Moon"),
    ("The Empress", "The Daughter of the Mighty Ones", "Daleth", "Venus"),
    ("The Emperor", "Son of the Morning, Chief among the Mighty", "Heh", "Aries"),
    ("The Hierophant", "The Magus of the Eternal", "Vav", "Taurus"),
    ("The Lovers", "The Children of the Voice; the Oracles of the Mighty Gods", "Zayin", "Gemini"),
    ("The Chariot", "The Child of the Powers of the Waters; the Lord of the Triumph of Light", "Cheth", "Cancer"),
    ("Strength", "The Daughter of the Flaming Sword", "Teth", "Leo"),
    ("The Hermit", "The Magus of the Voice of Power; the Prophet of the Eternal", "Yod", "Virgo"),
    ("Wheel of Fortune", "The Lord of the Forces of Life", "Kaph", "Jupiter"),
    ("Justice", "The Daughter of the Lords of Truth; the Ruler of the Balance", "Lamed", "Libra"),
    ("The Hanged Man", "The Spirit of the Mighty Waters", "Mem", "Water"),
    ("Death", "The Child of the Great Transformers; the Lord of the Gates of Death", "Nun", "Scorpio"),
    ("Temperance", "The Daughter of the Reconcilers; the Bringer-Forth of Life", "Samekh", "Sagittarius"),
    ("The Devil", "The Lord of the Gates of Matter; the Child of the Forces of Time", "Ayin", "Capricorn"),
    ("The Tower", "The Lord of the Hosts of the Mighty", "Peh", "Mars"),
    ("The Star", "The Daughter of the Firmament; the Dweller between the Waters", "Tzaddi", "Aquarius"),
    ("The Moon", "The Ruler of Flux and Reflux; the Child of the Sons of the Mighty", "Qoph", "Pisces"),
    ("The Sun", "The Lord of the Fire of the World", "Resh", "Sun"),
    ("Judgement", "The Spirit of the Primal Fire", "Shin", "Spirit and Fire"),
    ("The World", "The Great One of the Night of Time", "Tav", "Earth and Saturn"),
]
MAJOR_ARCANA = [row[0] for row in MAJOR_DATA]
SUITS = ["Wands", "Cups", "Swords", "Pentacles"]
RANKS = ["Ace", "2", "3", "4", "5", "6", "7", "8", "9", "10",
         "Page", "Knight", "Queen", "King"]

ELEMENTS = dict(zip(SUITS, ["Fire", "Water", "Air", "Earth"]))
WORLDS = dict(zip(SUITS, ["Atziluth", "Briah", "Yetzirah", "Assiah"]))
SEPHIROTH = ["Kether", "Chokmah", "Binah", "Chesed", "Geburah",
             "Tiphareth", "Netzach", "Hod", "Yesod", "Malkuth"]

# Entries for ranks 2 through 10, in rank order:
# (Book T title suffix, planet, sign).
DECAN_DATA = {
    "Wands": [
        ("Dominion", "Mars", "Aries"),
        ("Established Strength", "Sun", "Aries"),
        ("Perfected Work", "Venus", "Aries"),
        ("Strife", "Saturn", "Leo"),
        ("Victory", "Jupiter", "Leo"),
        ("Valour", "Mars", "Leo"),
        ("Swiftness", "Mercury", "Sagittarius"),
        ("Great Strength", "Moon", "Sagittarius"),
        ("Oppression", "Saturn", "Sagittarius"),
    ],
    "Cups": [
        ("Love", "Venus", "Cancer"),
        ("Abundance", "Mercury", "Cancer"),
        ("Blended Pleasure", "Moon", "Cancer"),
        ("Loss in Pleasure", "Mars", "Scorpio"),
        ("Pleasure", "Sun", "Scorpio"),
        ("Illusionary Success", "Venus", "Scorpio"),
        ("Abandoned Success", "Saturn", "Pisces"),
        ("Material Happiness", "Jupiter", "Pisces"),
        ("Perfected Success", "Mars", "Pisces"),
    ],
    "Swords": [
        ("Peace Restored", "Moon", "Libra"),
        ("Sorrow", "Saturn", "Libra"),
        ("Rest from Strife", "Jupiter", "Libra"),
        ("Defeat", "Venus", "Aquarius"),
        ("Earned Success", "Mercury", "Aquarius"),
        ("Unstable Effort", "Moon", "Aquarius"),
        ("Shortened Force", "Jupiter", "Gemini"),
        ("Despair and Cruelty", "Mars", "Gemini"),
        ("Ruin", "Sun", "Gemini"),
    ],
    "Pentacles": [
        ("Harmonious Change", "Jupiter", "Capricorn"),
        ("Material Works", "Mars", "Capricorn"),
        ("Earthly Power", "Sun", "Capricorn"),
        ("Material Trouble", "Mercury", "Taurus"),
        ("Material Success", "Moon", "Taurus"),
        ("Success Unfulfilled", "Saturn", "Taurus"),
        ("Prudence", "Sun", "Virgo"),
        ("Material Gain", "Venus", "Virgo"),
        ("Wealth", "Mercury", "Virgo"),
    ],
}

# Book T court titles, using the rank labels printed in its title table.
COURT_TITLES = {
    "Wands": {
        "Page": "The Princess of the Shining Flame; the Rose of the Palace of Fire",
        "Knight": "The Lord of the Flame and the Lightning; the King of the Spirits of Fire",
        "Queen": "The Queen of the Thrones of Flame",
        "King": "The Prince of the Chariot of Fire",
    },
    "Cups": {
        "Page": "The Princess of the Waters; the Lotus of the Palace of the Floods",
        "Knight": "The Lord of the Waves and the Waters; the King of the Hosts of the Sea",
        "Queen": "The Queen of the Thrones of the Waters",
        "King": "The Prince of the Chariot of the Waters",
    },
    "Swords": {
        "Page": "The Princess of the Rushing Winds; the Lotus of the Palace of Air",
        "Knight": "The Lord of the Winds and the Breezes; the King of the Spirits of Air",
        "Queen": "The Queen of the Thrones of Air",
        "King": "The Prince of the Chariot of the Winds",
    },
    "Pentacles": {
        "Page": "Princess of the Echoing Hills; Rose of the Palace of Earth",
        "Knight": "The Lord of the Wide and Fertile Land; the King of the Spirits of Earth",
        "Queen": "The Queen of the Thrones of Earth",
        "King": "The Prince of the Chariot of Earth",
    },
}
COURT_ROLES = {
    "Page": ("Princess (Knave)", "Earth", "Heh final"),
    "Knight": ("Mounted King (Knight/Lord)", "Fire", "Yod"),
    "Queen": ("Queen", "Water", "Heh"),
    "King": ("Prince (King)", "Air", "Vav"),
}


# Book T court chapters V–XX, pp. 159–173. A pair of signs denotes
# the last decan of the first sign and first two decans of the second.
# Rank keys are the RWS display names used elsewhere in this module.
COURT_SPANS = {
    "Wands": {"Knight": ("Scorpio", "Sagittarius"), "Queen": ("Pisces", "Aries"),
              "King": ("Cancer", "Leo")},
    "Cups": {"Knight": ("Aquarius", "Pisces"), "Queen": ("Gemini", "Cancer"),
             "King": ("Libra", "Scorpio")},
    "Swords": {"Knight": ("Taurus", "Gemini"), "Queen": ("Virgo", "Libra"),
               "King": ("Capricorn", "Aquarius")},
    "Pentacles": {"Knight": ("Leo", "Virgo"), "Queen": ("Sagittarius", "Capricorn"),
                  "King": ("Aries", "Taurus")},
}



# Printed titles that differ from the matching chapter headings, pp. 147–148.
TITLE_TABLE_VARIANTS = {
    "Ace of Cups": "The Root of the Powers of Water",
    "Ace of Swords": "The Root of the Powers of Air",
    "Ace of Pentacles": "The Root of the Powers of Earth",
    "Knight of Wands": "The Lord of the Flame and Lighting; the King of the Spirits of Fire",
    "Knight of Swords": "The Lord of the Wind and the Breezes; the King of the Spirits of Air",
    "Page of Pentacles": "The Princess of the Echoing Hills; the Rose of the Palace of Earth",
}

# The sequence is the printed order, whose numbering swaps Fortitude and Justice.
PRINTED_KEYS = (
    "0. The Foolish Man", "1. The Magician", "2. The High Priestess",
    "3. The Empress", "4. The Emperor", "5. The Hierophant", "6. The Lovers",
    "7. The Chariot", "11. Fortitude", "9. The Hermit", "10. The Wheel of Fate",
    "8. Justice", "12. The Hanged Man", "13. Death", "14. Temperance",
    "15. The Devil", "16. The Blasted Tower", "17. The Star", "18. The Moon",
    "19. The Sun", "20. The Judgment", "21. The Universe",
)


SYMBOLIC_VERSION = "book-t-1912.3"
SOURCES = {
    "Book T": {
        "edition": "The Equinox I(8), September 1912, pp. 143–210",
        "transcription": "https://tarot.recursive.eco/pages/book-t.html",
        "scan": "https://archive.org/details/IAPSOP-equinox_v1_n8_1912_Sep",
        "title tables": "Printed pp. 147–152, facsimile PDF pages 193–198",
        "trump paths": "Conventional Hebrew-letter path numbering; the title table prints letters and glyphs",
        "court scope": "Chapters V–XX, normalized to sign-relative degree bounds",
        "world scope": "World names are the conventional suit mapping; the card chapters generally use letters of the Name",
    },
    "Traditional astrology": {
        "reference": "Ptolemy, Tetrabiblos I, J. M. Ashmand translation, chapters XIV, XX and XXII",
        "text": "https://www.gutenberg.org/files/70850/70850-h/70850-h.htm",
        "detriment": "Opposite the traditional domicile, by derivation",
        "scope": "Sign-based dignity layer distinct from Book T’s contextual card dignities",
    },
}

SIGN_GROUPS = {
    "Cardinal": ("Aries", "Cancer", "Libra", "Capricorn"),
    "Fixed": ("Taurus", "Leo", "Scorpio", "Aquarius"),
    "Mutable": ("Gemini", "Virgo", "Sagittarius", "Pisces"),
}
MODALITIES = {sign: modality for modality, signs in SIGN_GROUPS.items() for sign in signs}
SIGN_RULERS = {
    "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury", "Cancer": "Moon",
    "Leo": "Sun", "Virgo": "Mercury", "Libra": "Venus", "Scorpio": "Mars",
    "Sagittarius": "Jupiter", "Capricorn": "Saturn", "Aquarius": "Saturn", "Pisces": "Jupiter",
}
EXALTATIONS = {
    "Aries": "Sun", "Taurus": "Moon", "Cancer": "Jupiter", "Virgo": "Mercury",
    "Libra": "Saturn", "Capricorn": "Mars", "Pisces": "Venus",
}
SIGN_ORDER = tuple(SIGN_RULERS)
TITLE_NOTES = {
    "The Fool": "The table prints Aithēr in Greek. Aethyr is a transliteration variant.",
    "Strength": "Book T uses Fortitude and prints XI. The RWS image is VIII.",
    "Justice": "Book T prints VIII in the title table. The RWS image is XI.",
    "Judgement": "Printed p. 152 shows Spirit and Fire glyphs. The RWS label uses the spelling Judgement.",
    "The World": "Book T calls this The Universe. Printed p. 152 shows Earth and Saturn glyphs.",
    "10 of Wands": "Chapter XXXV prints Malkuth of Vau, while the conventional Wands mapping is Yod / Atziluth. Treat the world field as a convention and preserve the printed discrepancy.",
    "7 of Cups": "Illusionary Success is the wording of this Book T table.",
    "Page of Pentacles": "The chapter heading omits both articles printed in the title table on p. 148.",
}


def sign_attribution(sign, planet=None):
    fields = {"Zodiac sign": sign, "Traditional sign ruler": SIGN_RULERS[sign],
              "Modality": MODALITIES[sign]}
    if planet is None:
        return fields
    opposite = SIGN_ORDER[(SIGN_ORDER.index(sign) + 6) % len(SIGN_ORDER)]
    candidates = {
        "domicile": SIGN_RULERS[sign], "exaltation": EXALTATIONS.get(sign),
        "detriment": SIGN_RULERS[opposite], "fall": EXALTATIONS.get(opposite),
    }
    fields["Direct planet"] = planet
    fields["Traditional sign dignities"] = [name for name, ruler in candidates.items() if planet == ruler]
    return fields


def build_correspondences():
    """Construct metadata independently of the random draw."""
    data = {}
    for number, (card, title, letter, attribution) in enumerate(MAJOR_DATA):
        data[card] = {
            "Golden Dawn": title,
            "Attribution": attribution,
            "Book T printed key": PRINTED_KEYS[number],
            "Hebrew letter": letter,
            "Hebrew character": "אבגדהוזחטיכלמנסעפצקרשת"[number],
            "Tree of Life path": str(number + 11),
        }
        if attribution in SIGN_RULERS:
            data[card].update(sign_attribution(attribution))
        elif attribution in set(SIGN_RULERS.values()):
            data[card]["Direct planet"] = attribution
        elif card == "The World":
            data[card].update({"Direct planet": "Saturn", "Element": "Earth"})
        elif card == "Judgement":
            data[card]["Element"] = "Fire"
        else:
            data[card]["Element"] = attribution
    for suit in SUITS:
        element, world = ELEMENTS[suit], WORLDS[suit]
        data[f"Ace of {suit}"] = {
            "Golden Dawn": {"Fire": "The Root of the Powers of Fire", "Water": "The Root of the Powers of the Waters",
                            "Air": "The Root of the Powers of the Air", "Earth": "The Root of the Powers of the Earth"}[element],
            "Element": element,
            "Qabalistic attribution": f"Kether in {world}",
            "Sephirah": "Kether", "World": world, "Pip number": 1,
        }
        for number, (title, planet, sign) in enumerate(DECAN_DATA[suit], 2):
            start = ((number - 2) % 3) * 10
            data[f"{number} of {suit}"] = {
                "Golden Dawn": f"The Lord of {title}",
                "Astrological attribution": f"{planet} in {sign}",
                "Decan": f"{start}-{start + 10} degrees of {sign}",
                "Element": element,
                "Qabalistic attribution": f"{SEPHIROTH[number - 1]} in {world}",
                "Sephirah": SEPHIROTH[number - 1], "World": world, "Pip number": number,
                "Decan degrees": [start, start + 10],
                **sign_attribution(sign, planet),
            }
        for rank, (role, subelement, letter) in COURT_ROLES.items():
            court = data[f"{rank} of {suit}"] = {
                "Golden Dawn": COURT_TITLES[suit][rank],
                "Book T court role": role,
                "Elemental attribution": f"{subelement} of {element}",
                "Tetragrammaton": letter,
                "Element": element, "Court subelement": subelement,
            }
            if rank == "Page":
                court["Book T celestial region"] = "One quadrant around the North Pole"
            else:
                start_sign, end_sign = COURT_SPANS[suit][rank]
                court["Book T zodiac span"] = {
                    "start": {"sign": start_sign, "degree": 20},
                    "end": {"sign": end_sign, "degree": 20},
                }
    for card, title in TITLE_TABLE_VARIANTS.items():
        data[card]["Book T title table variant"] = title
    data["10 of Wands"]["Book T printed letter of the Name"] = "Vau (ו)"
    for card, note in TITLE_NOTES.items():
        data[card]["Source note"] = note
    return data


CORRESPONDENCES = build_correspondences()


