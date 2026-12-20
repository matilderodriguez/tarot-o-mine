# Retro-Hermetic console review

Feature branch `feature/retro-hermetic-console`, based on `feature/golden-dawn-ai-reading` at `da5c84b5c958b3dfe065f46dd60b60729dff433a`. Eight baseline tests passed before edits.

## Baseline engine audit

| Behavior | Quick | Interactive |
| --- | --- | --- |
| Decks | 22 Major Arcana or 78 Full Deck | 78 Full Deck, 22 Major Arcana, or 56 Minor Arcana |
| Shuffle and cuts | Fisher–Yates with `secrets.randbelow`. Two sequential bounded random cuts. Minimum of six or the required spread size per pile, whichever is larger. | Fisher–Yates with `secrets.randbelow`. Uniform choice of valid cut-point pairs. Minimum of six or the reserved main-card count per pile, whichever is larger. |
| Selected pile | Random. Shuffle again, then extract in the original pop-from-end order. | Random or explicit. Preserve shuffled order within the chosen pile. Append other piles in pile order on request. |
| Extraction | Main, then one or two of its clarifiers, repeated per main card. No replacement. | Reserve all pending mains. Clarifiers can only be drawn against revealed positions with unreserved cards. Finish pending mains before starting a linked follow-up. UI retains its existing ten-main cap, reduced for smaller decks or low availability. |
| State and export | Server-side session and visit history. Current reading, question IDs, positions, relationships, and audit log persist for the visit. | Same state model. Export includes revealed cards and draw log, public pile sizes and remaining count. Hidden identities and future order are omitted. |

The branch moves the engine into `engine.py` and passes the optional Quick question into the initial question record before pile selection and extraction. No random calls, constraints or draw ordering changed. The deck engine still supports legacy reversed data for callers. The Streamlit entry point uses upright draws only. The preview branch previously offered a gated API path and a post-draw quick question. Hermathena now prepares only a manual clipboard prompt from a separate allowlisted projection.

## Artwork and symbolic data

- The 78 locally bundled WebP scans use the preview branch’s Wikimedia Commons filename map. Each file retains its full printed border and aspect ratio. Anton and Barlow Condensed ship with their SIL Open Font Licenses.
- The all-card fixture records the title table, trump Hebrew characters and decan planet/sign from the Recursive Tarot transcription of **Book T**, *The Equinox* I(8), September 1912, pp. 143–210. The Aces and courts were checked against their chapter headings. Case and punctuation are normalized in the fixture test. Source notes retain the Fool’s transliteration, alternate trump numbering and rank labels, and the difference between the table and supplemental attributions. [Transcription](https://tarot.recursive.eco/pages/book-t.html) · [1912 scan](https://archive.org/details/IAPSOP-equinox_v1_n8_1912_Sep)
- RWS labels and numbering follow the artwork. Book T’s rank names and English titles are preserved as metadata. Thoth correspondences are outside this dataset. Trump paths and element supplements follow the transcription’s editorial attributions. The twelve mounted King, Queen, and Prince degree spans and the four Princess polar regions were cross-checked against the 1912 issue’s OCR and transcription, chapters V–XX. The Ten of Wands chapter prints Vau where conventional Wands metadata uses Yod / Atziluth. Its source note preserves that discrepancy. The suit-to-world mapping remains a conventional layer.
- Traditional sign rulers and exaltations/falls were cross-checked against Ptolemy’s *Tetrabiblos*, Book I, Ashmand translation, chapters XX and XXII. Detriment is derived as the sign opposite domicile. Modalities use the modern grouping of equinoctial/solstitial, fixed and bicorporeal signs. Sign dignity is distinct from Book T’s contextual card dignities. [Tetrabiblos](https://www.gutenberg.org/files/70850/70850-h/70850-h.htm)

## Review

The approved render guided the condensed ivory wordmark, green terminal palette, chamfered preset controls, matte dual-aperture carrier, recessed edges and shared caption rail. The app adds touch-sized reading controls, labels captions with actual drawn cards and Book T titles, and places the second clarifier beneath the first pair at the same image scale. The terminal runs immediately after the preset tap. Hermathena shows the manual prompt workflow with the full card borders and an explicit link to ChatGPT. System status icons and generated interpretation copy were omitted.

| Screen | Capture |
| --- | --- |
| Home | [390 × 844](01-home-390.png) · [desktop](07-home-desktop.png) · [WebKit](11-home-webkit-390.png) |
| Quick text | [390 × 844](02-quick-text-390.png) · [desktop](09-quick-text-desktop.png) |
| Illustrated 3+3 | [390 × 844](03-illustrated-3-plus-3-390.png) · [desktop](08-illustrated-desktop.png) · [WebKit](12-illustrated-webkit-390.png) |
| Illustrated 5+10 | [390 × 844](04-illustrated-5-plus-10-390.png) · [full spread](04-illustrated-5-plus-10-full-390.png) |
| Interactive reveal | [390 × 844](05-interactive-reveal-390.png) |
| Hermathena | [390 × 844](06-hermathena-390.png) · [desktop](10-hermathena-desktop.png) · [WebKit](13-hermathena-webkit-390.png) |

### Run from the feature branch

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py --server.address 0.0.0.0 --server.port 3000 --server.headless true
```

On an iPhone connected to the same Wi‑Fi, open Safari and enter `http://<computer-LAN-IP>:3000` using the host’s LAN IPv4 address. For the private Codex Cloud preview, open the authenticated preview link from the task while signed in as the environment owner.

If an iPhone opens the portal in the ChatGPT in-app browser, tap the Safari compass to move to Safari. Sign in to the same ChatGPT account and workspace there, then reopen the private portal. The public deployment is independent of the draft branch.

For scripted review run `python -m unittest discover -s tests -v`, install Playwright in the same environment, then run `python tests/browser_review.py --chromium /path/to/chromium` with the app serving on port 3000. Use `python -m playwright install webkit` and `python tests/browser_review.py --webkit` to repeat the WebKit checks on a supported host.

### Verification results

14 tests passed. Chromium 156 ran against the actual Streamlit app at 390 × 844 with iPhone 13 emulation, and at 1440 × 1000. Checks covered no horizontal overflow, keyboard focus, touch targets, long questions and wrapped captions, artwork decode, all presets, stable view switching, wordmark reset, revealed-only prompts, follow-ups, clipboard copy and manual copy when the API was unavailable. The screenshot run made no requests to external origins. A separate WebKit 27.2 run on Linux used a 390 × 844 iPhone viewport, verified touch, artwork decode and direct clipboard copy, and exercised manual selection with the Clipboard API unavailable. Physical iPhone Safari remains outside these runs.

The three Quick presets took 148, 119 and 143 ms from the scripted tap to visible text on the local Cloud browser (143 ms median, one sample per preset). Each open Quick reading required one tap. These results describe this run.
