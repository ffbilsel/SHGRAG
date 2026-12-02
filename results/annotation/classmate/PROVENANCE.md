# Provenance of the rubric sheets (returned 2026-12-02)

- The five sheets were filled by the second annotator, Bünyamin Tokdemir, a computer engineering student at Istanbul Technical University (İTÜ) (who did the main work, according to the author), **with Claude as an assistant** (author's statement; each row
  originally carried `[Claude, LLM-filled; author labels were visible]`, removed in the copy in `res/`).
- The ground-truth columns are part of the sheets by design, so "labels visible" is expected here; the
  scores are nevertheless **AI-assisted**, not an independent human expert rating.
- `scores/<sheet>.json`: `shgrag rubric-score <sheet> --key results/annotation/<sheet>.csv` (share of 1s per
  condition and stratum). `scores/<sheet>_kappa_vs_llmjudge.json`: agreement with the Claude Sonnet pilot.
