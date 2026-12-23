# Tarot o’ Mine

*Your questions. Your cards. Your intuition.*

An independent digital tarot studio by **Matilde Rodríguez**, built around the Rider–Waite–Smith deck. Draw an open spread or start with a question, then explore the same cards in a compact text view or an illustrated view that preserves their printed borders.

[Open Tarot o’ Mine on Streamlit](https://tarot-o-mine.streamlit.app/) · [Mobile and desktop screenshots](docs/review/README.md#review)

<a href="docs/review/03-illustrated-3-plus-3-390.png"><img src="docs/review/03-illustrated-3-plus-3-390.png" width="300" alt="Tarot o’ Mine on mobile, showing a main card and its clarifier mounted side by side with their Book T titles"></a>

## Design principles

Tarot o’ Mine separates three layers: **card selection**, **symbolic reference data**, and **interpretation**. The Python engine selects cards independently of the question; Hermathena packages the revealed spread for interpretation in ChatGPT. No language model chooses or replaces cards, and no paid AI API is required.

The interface draws on retro instrument panels, olive-green surfaces, phosphor typography and recessed card mounts. The illustrated and terminal views represent the same reading.

## Draw a reading

Open **User Guide** for step-by-step instructions in English or Spanish.

Enter an optional question and select one of the quick spreads. Each spread starts with a fresh deck of upright cards.

| Quick spread | Main cards | Clarifiers |
| --- | ---: | ---: |
| Major Arcana · 3+3 | 3 | 1 per main |
| Full Deck · 3+3 | 3 | 1 per main |
| Full Deck · 5+10 | 5 | 2 per main |

In **Interactive Reading**, choose the full deck, Major Arcana, or Minor Arcana. Pick a pile or let the app choose, reveal cards at your own pace, and add clarifiers or related follow-up questions. You can draw from unused piles when you need more cards.

Switch between **Text** and **Cards** at any point in the same reading. Expand **View Full Spread** for a compact overview of every revealed main card and clarifier. Select any illustrated card to open its full artwork in a new browser tab. The wordmark returns you to the start, and **Session export** downloads the revealed cards, questions and draw history as JSON. Reading history stays available for the current visit.

## Reading workflow

- **Quick Reading:** choose a preset for an immediately revealed spread.
- **Interactive Reading:** select a deck (78 full, 22 major or 56 minor cards), choose automatic or manual pile selection, and reveal main cards individually or together.
- **Clarify:** attach additional cards to a revealed position, optionally with a specific question.
- **Follow-up:** create a related spread after revealing pending main cards, retaining the original reading. Unused piles can be added if more cards are needed.
- **Context-minimal reading:** begin with an open question or no personal background; add context later through Hermathena's comparison workflow.

The bilingual in-app User Guide covers these workflows, copying, symbolic foundations, export and session history.

## Randomness and session integrity

The engine uses Python's `secrets` module and Fisher–Yates shuffling, rather than a language model or a seeded pseudorandom generator.

| Stage | Quick reading | Interactive reading |
| --- | --- | --- |
| Initial shuffle | Fisher–Yates | Fisher–Yates |
| Three-pile cut | Sequential random cuts | Random eligible cut pair |
| Pile selection | Random | Random or manual |
| Selected pile reshuffle | Yes | No |
| Extraction | Without replacement | Without replacement |
| Orientation in app | Upright | Upright |

Quick readings enforce a minimum pile size sufficient for the entire preset. Interactive readings reserve cards for pending main positions. Questions do not influence card selection. Session JSON records the selected pile, pile sizes, revealed cards, clarifier relationships and draw actions; it does not expose the unrevealed deck order.

## Explore with Hermathena

**Hermathena Symbolic Inteliggenx** prepares an English or Spanish interpretation prompt from your revealed cards. **Symbolic foundations** shows each card’s Book T title, applicable correspondences, and links to the 1912 facsimile.

Hermathena displays the complete revealed spread from your current reading. Select **Copy & Open ChatGPT**, then paste and send the prompt in the ChatGPT tab. You can keep the original response in the session and copy a comparison prompt after adding context. Tarot o’ Mine draws the cards in Python and prepares prompts without API credentials. [Hermathena walkthrough](AI_SETUP.md)

### Interpretation method

Hermathena requests a visual-first response with a compact spread overview, meaningful symbolic diagrams, concise micro-system analysis and a focused synthesis. Visual rendering depends on the receiving ChatGPT interface. Hermathena prepares structured symbolic data and instructions to interpret only the revealed cards, preserve positions and clarifier relationships, examine each main card with its clarifiers, and integrate patterns across related spreads. Historical Golden Dawn Book T attributions are distinguished from traditional correspondences. Symbolic interpretation is not evidence of another person's private thoughts or future events.

## Project structure

| File | Responsibility |
| --- | --- |
| `engine.py` | Independent draw engine and session export |
| `golden_dawn.py` | Symbolic correspondence data |
| `ai_reading.py` | Structured interpretation and comparison prompts |
| `ai_ui.py` | Hermathena interface |
| `reading_ui.py` | Card display and copying |
| `user_guide.py` | Bilingual in-app documentation |
| `app.py` | Streamlit application and session navigation |
| `static/cards/` | Bundled historical card artwork |
| `visuals/` | Visual styling and fonts |
| `tests/` | Regression tests |

## Run this version locally

Use Python 3.13 to reproduce the tested setup.

```sh
git clone --branch main https://github.com/matilderodriguez/tarot-o-mine.git
cd tarot-o-mine
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. Run the test suite with `python -m unittest discover -s tests -v`. The draw audit, mobile checks, and historical source notes are in the [review guide](docs/review/README.md).

## Validation status

The repository includes automated tests and historical review screenshots. Those screenshots document the earlier reviewed interface; they are not proof that subsequent changes have been verified on a physical iPhone. Recent mobile image-delivery and view-switching changes still require device-level regression testing.

## Credits

**Matilde Rodríguez** created Tarot o’ Mine as a project in symbolic systems, interaction design, and algorithmic randomness. The olive console, phosphor text and recessed card carriers frame historical Rider–Waite–Smith illustrations by **Pamela Colman Smith**. [Wikimedia Commons scans](https://commons.wikimedia.org/wiki/Category:Rider-Waite-Smith_tarot_deck_(TaionWC))

Tarot o’ Mine is intended for symbolic reflection and personal exploration.

© 2026 Tarot o’ Mine
