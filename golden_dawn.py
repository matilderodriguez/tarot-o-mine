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
        "Knight": "The Lord of the Flame and Lightning; the King of the Spirits of Fire",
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
        "Knight": "The Lord of the Wind and the Breezes; the King of the Spirits of Air",
        "Queen": "The Queen of the Thrones of Air",
        "King": "The Prince of the Chariot of the Winds",
    },
    "Pentacles": {
        "Page": "The Princess of the Echoing Hills; the Rose of the Palace of Earth",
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


def build_correspondences():
    """Construct metadata independently of the random draw."""
    data = {}
    for number, (card, title, letter, attribution) in enumerate(MAJOR_DATA):
        data[card] = {
            "Golden Dawn": title,
            "Attribution": attribution,
            "Hebrew letter": letter,
            "Tree of Life path": str(number + 11),
        }
    for suit in SUITS:
        element, world = ELEMENTS[suit], WORLDS[suit]
        data[f"Ace of {suit}"] = {
            "Golden Dawn": f"The Root of the Powers of {element}",
            "Element": element,
            "Qabalistic attribution": f"Kether in {world}",
        }
        for number, (title, planet, sign) in enumerate(DECAN_DATA[suit], 2):
            start = ((number - 2) % 3) * 10
            data[f"{number} of {suit}"] = {
                "Golden Dawn": f"The Lord of {title}",
                "Astrological attribution": f"{planet} in {sign}",
                "Decan": f"{start}-{start + 10} degrees of {sign}",
                "Element": element,
                "Qabalistic attribution": f"{SEPHIROTH[number - 1]} in {world}",
            }
        for rank, (role, subelement, letter) in COURT_ROLES.items():
            data[f"{rank} of {suit}"] = {
                "Golden Dawn": COURT_TITLES[suit][rank],
                "Book T court role": role,
                "Elemental attribution": f"{subelement} of {element}",
                "Tetragrammaton": letter,
            }
    return data


CORRESPONDENCES = build_correspondences()


