# Retro-Hermetic console review

Feature branch `feature/retro-hermetic-console`, based on `feature/golden-dawn-ai-reading` at `da5c84b5c958b3dfe065f46dd60b60729dff433a`. Eight baseline tests passed before edits.

This is the consolidated review for the draft pull request. The scope covers the approved render, the preserved draw workflows, local Rider–Waite–Smith artwork, source-backed Book T metadata, and Hermathena’s manual ChatGPT workflow. The screenshot table and browser checks below cover the delivered Streamlit app. The public deployment is outside this review.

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

The 78 locally bundled scans use the preview branch’s Wikimedia Commons filename map and preserve their printed borders. Anton and Barlow Condensed ship with their SIL Open Font Licenses. [RWS scans](https://commons.wikimedia.org/wiki/Category:Rider-Waite-Smith_tarot_deck_(TaionWC))

| Printed evidence | What it establishes |
| --- | --- |
| [Book T pp. 147–148, PDF pp. 193–194](https://archive.org/download/IAPSOP-equinox_v1_n8_1912_Sep/IAPSOP-equinox_v1_n8_1912_Sep.pdf#page=193) | Ace and court titles. Six table variants are kept alongside the chapter headings, including the table’s “Lighting” and the chapter’s “Lightning” for the Knight of Wands. |
| [Book T pp. 148–149, PDF pp. 194–195](https://archive.org/download/IAPSOP-equinox_v1_n8_1912_Sep/IAPSOP-equinox_v1_n8_1912_Sep.pdf#page=194) | All 36 numbered-minor titles and their planet/sign glyphs. The printed wording includes “Illusionary Success.” |
| [Book T pp. 150–152, PDF pp. 196–198](https://archive.org/download/IAPSOP-equinox_v1_n8_1912_Sep/IAPSOP-equinox_v1_n8_1912_Sep.pdf#page=196) | All 22 trump titles, numbered keys and Hebrew letters. The print shows Air for the Fool, Water for the Hanged Man, Spirit and Fire for Judgment, and Earth and Saturn for the Universe. The print’s Fortitude XI and Justice VIII are retained in the prompt alongside RWS card names. The scans show the RWS numbering. |
| [Book T p. 159, PDF p. 205](https://archive.org/download/IAPSOP-equinox_v1_n8_1912_Sep/IAPSOP-equinox_v1_n8_1912_Sep.pdf#page=205) | The footnote explicitly maps the mounted Kings to Knights and the chariot Princes to Kings. Chapters V–XX provide twelve spans and four Princess polar regions, cross-checked against the scan’s OCR and the transcription. |
| [Book T p. 188, PDF p. 234](https://archive.org/download/IAPSOP-equinox_v1_n8_1912_Sep/IAPSOP-equinox_v1_n8_1912_Sep.pdf#page=234) | The Ten of Wands chapter prints Malkuth of Vau. The conventional Wands layer uses Yod / Atziluth. Both are identified in the prompt. |
| [Ptolemy, Tetrabiblos I, Ashmand translation](https://www.gutenberg.org/files/70850/70850-h/70850-h.htm#CHAPTER_I_XX) | Sign rulership, exaltation and fall. Detriment is derived as the sign opposite domicile. Modalities use the modern grouping of equinoctial/solstitial, fixed and bicorporeal signs. |

The facsimile’s title tables were inspected directly. Individual chapter headings and court bounds also use the edition’s transcription. Path numbers and suit-to-world names remain conventional correspondences, separate from the printed title-table fields. Thoth remains outside this dataset. [Recursive Tarot transcription](https://tarot.recursive.eco/pages/book-t.html)

In Hermathena, open **Symbolic foundations · Book T** and select a revealed card by spread and role. Its title, applicable attributions and page links appear in the panel. The separate traditional-correspondence group contains the path, Sephirah/world and sign-based metadata when applicable. [Mobile capture of the panel](14-symbolic-foundations-390.png)

## Review

The second pass compared the mobile screenshot with the approved three-panel render. The card carrier takes up about 372 px of the 390 px viewport. The first pair begins around y=172 px for an open reading, about 25 px earlier than the first implementation. Copy, Text/Cards and Hermathena stay pinned above the images as the reader scrolls. The position counter follows the current card group. The frame uses a matte grain and recessed bevel, with the printed card images above the grain layer. The caption rails expand for long Book T titles. A 5+10 spread mounts the second clarifier at the same image scale below its pair.

Hermathena opens the complete revealed spread from the current reading. Each main stays with its clarifiers and all images preserve their original printed borders. **Copy & Open ChatGPT** copies the complete prompt and opens ChatGPT in a new tab; the reader pastes and sends it there. A bilingual **User Guide** is available from Home and Hermathena.

| Screen | Capture |
| --- | --- |
| Home | [390 × 844](01-home-390.png) · [desktop](07-home-desktop.png) · [WebKit](11-home-webkit-390.png) |
| User Guide | [390 × 844, Español](17-user-guide-390.png) |
| Quick text | [390 × 844](02-quick-text-390.png) · [desktop](09-quick-text-desktop.png) |
| Illustrated 3+3 | [390 × 844](03-illustrated-3-plus-3-390.png) · [desktop](08-illustrated-desktop.png) · [WebKit](12-illustrated-webkit-390.png) |
| Illustrated 5+10 | [390 × 844](04-illustrated-5-plus-10-390.png) · [full spread](04-illustrated-5-plus-10-full-390.png) · [controls at the last card](16-pinned-controls-390.png) |
| Interactive reveal | [390 × 844](05-interactive-reveal-390.png) · [with linked clarifier](15-interactive-clarifier-390.png) |
| Hermathena | [390 × 844](06-hermathena-390.png) · [desktop](10-hermathena-desktop.png) · [WebKit](13-hermathena-webkit-390.png) |

### Run from the feature branch

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py --server.address 0.0.0.0 --server.port 3000 --server.headless true
```

### iPhone y acceso a la vista privada

La vista privada depende de la sesión de Codex Cloud. En la comprobación, Streamlit respondió con HTTP 200 en el entorno y el portal devolvió «401 Sign in required» a una solicitud sin sesión. Eso confirma que el servicio está activo y que el portal exige autenticación. La prueba no verifica la sesión del iPhone.

Para revisar las capturas desde el móvil, abre directamente los enlaces de la tabla. Para probar la app desde un iPhone sin usar el portal de Codex, ejecuta el comando anterior en un ordenador de la misma red Wi‑Fi y abre `http://<IP-local-del-ordenador>:3000` en Safari. Usa la IP local que muestra el ordenador. Esta prueba usa la rama del borrador y la red local.

For scripted review run `python -m unittest discover -s tests -v`, install Playwright in the same environment, then run `python tests/browser_review.py --chromium /path/to/chromium` with the app serving on port 3000. Use `python -m playwright install webkit` and `python tests/browser_review.py --webkit` to repeat the WebKit checks on a supported host.

### Verification results

16 tests passed. Chromium 156 ran against the actual Streamlit app at 390 × 844 with iPhone 13 emulation, and at 1440 × 1000. Checks covered no horizontal overflow, keyboard focus, touch targets, long questions and wrapped captions, artwork decode, all presets, stable view switching, wordmark reset, revealed-only prompts, follow-ups, clipboard copy and manual copy when the Clipboard API was unavailable. Streamlit widget tests check all 15 options and a selection in the foundations panel. Chromium verified a cited title against the prompt, preserved a question from Home through manual setup, and checked that the clarifier question appears beside the same card in Text, Cards, JSON and the prompt. The partial export contained one revealed main, its clarifier and two pending positions with hidden identities omitted. The comparison test copied a prompt with one revealed main, revealed a second main, switched to Spanish, then pasted the original response. The comparison payload kept the first prompt byte for byte and retained its English interpretation language. The Spanish preference survived leaving and reopening Hermathena. The screenshot run made no requests to external origins. A separate WebKit 27.2 run on Linux used a 390 × 844 iPhone viewport, verified touch, artwork decode, and the single action that copies and opens ChatGPT. The manual fallback was exercised with the Clipboard API unavailable. Both engines also exercised a 320 px viewport and switched to Text from the bottom of the 15-card spread. Chromium verified that Copy works at the final group while leaving the reading scrolled. Physical iPhone Safari and the authenticated iPhone portal remain outside these runs.

The three Quick presets took 141, 158 and 135 ms from the scripted tap to visible text on the local Cloud browser (141 ms median, one sample per preset). Each open Quick reading required one tap. These results describe this run.
