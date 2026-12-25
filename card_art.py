"""Filename mapping for the historical Pamela Colman Smith scans."""
from hashlib import md5
from urllib.parse import quote
from engine import MAJORS

CARD_FILES = {card: f"RWS Tarot {i:02d} {card.removeprefix('The ')}.jpg" for i, card in enumerate(MAJORS)}
for suit, prefix in [('Wands','Wands'),('Cups','Cups'),('Swords','Swords'),('Pentacles','Pents')]:
    for i, rank in enumerate(['Ace', *map(str, range(2,11)), 'Page','Knight','Queen','King'], 1):
        CARD_FILES[f'{rank} of {suit}'] = f'{prefix}{i:02d}.jpg'

def artwork_url(card_name):
    filename = CARD_FILES[card_name].replace(' ', '_')
    digest = md5(filename.encode('utf-8')).hexdigest()
    return f'https://upload.wikimedia.org/wikipedia/commons/{digest[0]}/{digest[:2]}/{quote(filename)}'


def thoth_artwork_count():
    from pathlib import Path
    root = Path(__file__).resolve().parent / 'static' / 'thoth'
    return sum((root / (Path(name).stem + '.webp')).is_file() for name in CARD_FILES.values())


def thoth_artwork_url(card):
    """External edition; court order provisionally mapped Princess, Prince, Queen, Knight."""
    base = "https://www.crowleythoth.org/assets/cards/thoth/thoth-"
    if card in MAJORS:
        number = {"Justice": 8, "Strength": 11}.get(card, MAJORS.index(card))
        return f"{base}{number:02d}.jpg"
    rank, suit = card.split(" of ", 1)
    number = {"Ace": 1, "Page": 11, "King": 12, "Queen": 13, "Knight": 14}.get(rank)
    if number is None:
        number = int(rank)
    suit = "disks" if suit == "Pentacles" else suit.lower()
    return f"{base}{suit}{number:02d}.jpg"
