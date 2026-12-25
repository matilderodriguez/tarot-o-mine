# Paired reading evaluation

Use identical revealed cards, questions, language and artwork tradition for both engines. These are synthetic fixtures, not actual readings. Run each independently without showing it the other response. Preserve actual outputs for review; do not score prompts as if they were generated readings.

| Case | Question | Main → clarifiers | Focus |
|---|---|---|---|
| A (RWS) | What tension does this situation express? | 3 of Swords → 4 of Swords; 6 of Swords → Ace of Cups; 7 of Swords → Page of Wands | Decan analogy across different roles, without inventing clarifier links |
| B (RWS) | What changes across these positions? | Ace of Wands → Ace of Swords; Ace of Swords → Ace of Wands | Synthetic reciprocal-role fixture only; repeated identities are not a valid single native draw. Use two separate spreads from separate sessions for live comparison. |
| C (Thoth) | What is the central tension? | The Emperor → 5 of Cups; The Star → 8 of Disks; The Magus → 2 of Swords | Tradition-specific imagery and historical attribution separation |
| D (RWS) | What should I understand about this situation? | The Fool → 4 of Pentacles; 9 of Cups → Queen of Swords; The Hermit → 2 of Wands | No obligation to find a strong relational invariant |

For case C use canonical input names 8 of Pentacles and The Magician; display names follow Thoth. Case B is a cross-session comparison only.

## Acceptance criteria

- Both: exact question, all revealed cards, correct clarifier links, contextual synthesis, no invented positions or factual claims.
- V2: specific iconography and symbolic interaction lead the interpretation.
- V3: supported relationships and transformations lead the interpretation; explain contextual relevance or explicitly mark structural-only observations.
- Visuals: each render contributes distinct information; no duplicated full-width graphs, legible labels, no invented imagery.
- Record observations separately per engine: supported / partial / absent, with examples. Do not aggregate into a winner score.
- A shared conclusion is acceptable; forced differences are not.
- A missing meaningful pattern is acceptable; fabricated novelty is not.

Actual model outputs and mobile rendering must be reviewed before claiming qualitative validation. Automated tests only establish software behavior.

## Editorial experiment: paired baseline and candidate

Baseline: cc7c198caa21506758d35c63c1ca93b70389f6bf.
Candidate: experiment/editorial-readings. The application UI and export schema are out of scope.

Run `python -m hermathena.export_evaluation OUTPUT_DIR` on the candidate. To produce baseline prompts, use the same exporter in a separate baseline checkout (copy only hermathena/export_evaluation.py into that checkout). Compare corresponding JSON files for exact equality before evaluating responses. Case B remains a separate cross-session test.

For each of A, C and D, run baseline V2, candidate V2, baseline V3 and candidate V3 in fresh chats with the same model and reasoning setting. Do not expose other responses or version labels to the model. Save all twelve responses and inspect mobile rendering. Compare within each engine first, then assess differentiation between engines. Record exact examples of depth, relevance, redundancy, evidence quality and visual usefulness; reject any loss of card or question fidelity. Do not publish on the basis of automated regression tests alone.

The exporter and tests do not invoke a model or establish qualitative improvement.
