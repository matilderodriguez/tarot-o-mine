# Tarot o’ Mine

*Your questions. Your cards. Your intuition.*

An independent digital tarot studio by **Matilde Rodríguez**, combining the symbolism of the Rider–Waite–Smith deck with a Python-based random card engine and a flexible reading experience.

**[Launch Tarot o’ Mine](https://tarot-o-mine.streamlit.app/)**

## Concept

Tarot o’ Mine is designed around the experience of working with a physical deck: shuffling, cutting, choosing a pile, revealing cards and exploring their relationships through clarifiers and follow-up questions.

The project separates **card selection from interpretation**. Cards are drawn programmatically without AI intervention, while their symbolic interpretation remains open to the reader.

## Reading modes

### Quick Reading

A one-tap spread with no question required. Each reading starts with a fresh deck and uses upright cards.

| Spread | Main cards | Clarifiers | Total |
| --- | ---: | ---: | ---: |
| Major Arcana · 3 + 3 | 3 | 1 per card | 6 |
| Full Deck · 3 + 3 | 3 | 1 per card | 6 |
| Full Deck · 5 + 10 | 5 | 2 per card | 15 |

### Interactive Reading

- Choose the full 78-card deck, 22 Major Arcana or 56 Minor Arcana.
- Set a question or leave it open; select the number of main cards and whether to include reversals.
- Shuffle and cut the deck into three piles, choosing one manually or at random.
- Reveal cards individually or together.
- Add multiple clarifiers, with optional questions attached to each.
- Continue with related questions using the remaining cards in the same session.
- Add unused piles when more cards are needed, without reshuffling the cards already drawn.
- Switch to a cards-only reading view for uninterrupted visual exploration.

## Randomness and session integrity

The selection engine uses Python's `secrets` module as its source of cryptographically strong randomness.

```text
Select deck → Fisher–Yates shuffle → Three-pile cut → Select pile → Reveal
```

Quick Reading additionally reshuffles the selected pile before drawing. Interactive readings retain the remaining pile order. Cards are drawn without replacement, so a card cannot recur within the same reading session. When reversals are enabled, orientation is selected randomly at the time of drawing.

No language model selects, rearranges or substitutes cards. A fresh session creates a new shuffle. Random selection does not imply predictive accuracy or establish the validity of any interpretation.

## Reading records and AI-assisted interpretation

Each session can be exported as structured JSON, including the questions, main cards, orientations, clarifiers, links between questions and draw history. Unrevealed card identities are excluded from the export.

The exported record can be copied into ChatGPT for optional symbolic interpretation of the actual drawn cards. This is a separate step, not an integrated AI card-selection service.

Reading history is temporary and limited to the current visit. Export readings you wish to keep. Questions and session exports may contain personal information; share them selectively.

## Visual identity

A Victorian Gothic-inspired visual identity, drawing on vintage occult typography, antique poster design and memento mori symbolism. Deep plum and burgundy, aged gold, ornamental skulls, roses and interlaced motifs frame the reading experience. The theatrical typography and decorative composition are intentional elements of the project's art direction, not simply a dark-mode theme.

Card illustrations are by Pamela Colman Smith, from the historical Rider–Waite–Smith deck (1909–1910), sourced through [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Rider-Waite-Smith_tarot_deck_(TaionWC)). Selecting a card image opens its original scan. Image availability depends on the external artwork host.

## Technical implementation

- Python — deck management, session logic and JSON export.
- `secrets` and Fisher–Yates — randomisation and drawing without replacement.
- Streamlit — interactive interface and temporary session state.
- Custom CSS — visual presentation.
- Streamlit Community Cloud — deployment.

### Run locally

```sh
git clone https://github.com/matilderodriguez/tarot-o-mine.git
cd tarot-o-mine
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On Windows, activate the environment with `.venv\Scripts\activate` instead. No OpenAI API key is required to draw cards.

## Author

**Matilde Rodríguez**

An independent creative and technical project exploring symbolic systems, interaction design and algorithmic randomness.

---

*Shuffle. Reveal. Explore.*

Tarot o’ Mine is intended for symbolic reflection and personal exploration, not factual prediction or professional advice.

© 2026 Tarot o’ Mine
