# Use of AI in this project

Requested by the advisor for the final report (Nov 2026): state how, how much and where AI was used.
All items were confirmed by the author on 2026-11-14.

## 1. AI as the object of study (the system itself)

| Where | Model | Role |
|---|---|---|
| Conflict detection (`shgrag/reasoners.py`, `llm.py`) | Claude Opus 5.5 (`claude-opus-5-5`, effort medium) | the LLM whose detection, explanation and repair are evaluated in every condition (`text`, `text_deps`, `graph`, ablations), the whole-home scan and the repair–verify loop |
| Rubric pilot (`annotation.py`, `results/annotation/*_llmjudge_pilot.csv`) | Claude Sonnet 5.5 | a pilot judge used only to test the rubric sheets; its scores are **not** reported as expert results |
| Second label set and rubric sheets (`results/second_review_classmate/`, `results/annotation/classmate/`) | Claude (assistant of the second annotator) | the second annotator, Bünyamin Tokdemir, a computer engineering student at Istanbul Technical University (İTÜ), labelled the 75 items and scored the five rubric sheets with Claude as an assistant, without seeing the author's labels |

All prompts, the system prompt, the output schema and every response are cached (`.cache/llm`), so each
reported number can be re-scored without new calls. No model output was used as a label: ground truth,
errata and scan adjudications are the author's decisions. The returned second label set agrees with
them on 94.7% of items (second annotator, Claude-assisted).

## 2. AI as a development tool

| Activity | Tool | Extent | Human role |
|---|---|---|---|
| Code (pipeline, graph builder, retriever, evaluation, simulator, repair loop, tests, plots, demo) | Claude Code (Claude Opus 5.5) | every commit is co-authored (`Co-Authored-By` line in `git log`) | the author specified each component, reviewed the diffs, ran the tests and experiments, and decided what to keep |
| Planning and related-work exploration | ChatGPT | one planning conversation, summarised in `docs/chatgpt_conversation_summary.md` (kept local) and cited as `[GPT]` in `docs/TASK_PLAN.md` | ideas were filtered against the proposal and the advisor's scope; related work was read and checked in the original papers |
| Benchmark scenarios and rule adaptations | AI (Claude) | drafts of the homes, rules, label justifications and of the SmartThings / Home Assistant adaptations | the author checked and corrected every label, situation and outcome; `check-sources` verifies every source excerpt against its URL; the second annotator (a fellow student, Claude-assisted) re-labelled the disputed and hard cases |
| Report and poster text | AI (Claude) | drafts of the sections, then editing | the author checked the content, every claim and every number against `results/` |
| Held-out repair variants and edge perturbations | Claude Code | drafted from the author's / advisor's examples (e.g. real rain during watering) | each variant is checked against the original rules by the simulator; the expert judges the trade-off variants |

## 3. Safeguards against AI-induced errors

- **Deterministic checks:** the symbolic checker, the simulator, the repair verifier, the variant sanity checks and 80+ unit tests do not depend on an LLM.
- **No self-evaluation:** labels are never taken from model output. The second annotator's labels are compared with, never substituted for, the ground truth; their AI assistance is stated in the report. The Sonnet judge is only a pilot.
- **Frozen test split:** `MANIFEST.json` stores a content hash and a prompt fingerprint before any LLM run on the test homes.
- **Reproducibility:** every LLM call is cached with its prompt, so all reported numbers can be checked again.

## LaTeX paragraph for the report (draft)

```latex
\subsection*{Use of AI tools}
Claude Opus~5.5 is the language model under study: it produces every detection, explanation and repair that
the experiments evaluate. Claude Sonnet~5.5 was used only for a pilot of the rubric sheets and is not
reported as an expert result. No model output was used as a label; ground truth, label corrections and scan
adjudications are the author's decisions; the second annotator (Bünyamin Tokdemir, a computer engineering student at Istanbul Technical University (İTÜ))
worked with Claude as an assistant. During development, the code
was written with the help of Claude Code (all commits are co-authored), under the author's specification and
review; the tests, the symbolic checker and the simulator check the code independently of any LLM. A
ChatGPT conversation was used for planning and for a first map of related work, which was then checked in the
original papers. AI also drafted the benchmark scenarios and rule adaptations and the report and poster
sections; the author checked every label, source excerpt, claim and number.
```
