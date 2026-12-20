# Tarot o’ Mine

*Your questions. Your cards. Your intuition.*

An independent digital tarot studio by **Matilde Rodríguez**, built around the Rider–Waite–Smith deck. Draw an open spread or start with a question, then explore the same cards in a compact text view or an illustrated view that preserves their printed borders.

[Open Tarot o’ Mine on Streamlit](https://tarot-o-mine.streamlit.app/) · [Mobile and desktop screenshots](docs/review/README.md#review)

<a href="docs/review/03-illustrated-3-plus-3-390.png"><img src="docs/review/03-illustrated-3-plus-3-390.png" width="300" alt="Tarot o’ Mine on mobile, showing a main card and its clarifier mounted side by side with their Book T titles"></a>

## Draw a reading

Open **User Guide** for step-by-step instructions in English or Spanish.

Enter an optional question and select one of the quick spreads. Each spread starts with a fresh deck of upright cards.

| Quick spread | Main cards | Clarifiers |
| --- | ---: | ---: |
| Major Arcana · 3+3 | 3 | 1 per main |
| Full Deck · 3+3 | 3 | 1 per main |
| Full Deck · 5+10 | 5 | 2 per main |

In **Interactive Reading**, choose the full deck, Major Arcana, or Minor Arcana. Pick a pile or let the app choose, reveal cards at your own pace, and add clarifiers or related follow-up questions. You can draw from unused piles when you need more cards.

Switch between **Text** and **Cards** at any point in the same reading. The wordmark returns you to the start, and **Session export** downloads the revealed cards, questions and draw history as JSON. Reading history stays available for the current visit.

## Explore with Hermathena

**Hermathena Symbolic Inteliggenx** prepares an English or Spanish interpretation prompt from your revealed cards. **Symbolic foundations** shows each card’s Book T title, applicable correspondences, and links to the 1912 facsimile.

Hermathena displays the complete revealed spread from your current reading. Select **Copy & Open ChatGPT**, then paste and send the prompt in the ChatGPT tab. You can keep the original response in the session and copy a comparison prompt after adding context. Tarot o’ Mine draws the cards in Python and prepares prompts without API credentials. [Hermathena walkthrough](AI_SETUP.md)

## Run this version locally

Use Python 3.13 to reproduce the tested setup.

```sh
git clone --branch feature/retro-hermetic-console https://github.com/matilderodriguez/tarot-o-mine.git
cd tarot-o-mine
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`. Run the test suite with `python -m unittest discover -s tests -v`. The draw audit, mobile checks, and historical source notes are in the [review guide](docs/review/README.md).

## Credits

**Matilde Rodríguez** created Tarot o’ Mine as a project in symbolic systems, interaction design, and algorithmic randomness. The olive console, phosphor text and recessed card carriers frame historical Rider–Waite–Smith illustrations by **Pamela Colman Smith**. [Wikimedia Commons scans](https://commons.wikimedia.org/wiki/Category:Rider-Waite-Smith_tarot_deck_(TaionWC))

Tarot o’ Mine is intended for symbolic reflection and personal exploration.

© 2026 Tarot o’ Mine
