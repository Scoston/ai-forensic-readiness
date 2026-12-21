# Case 011 — multi-model, structured versus minimal guidance (2026-12-20)

**Synthetic evidence-only exploratory AI pilot, not a product evaluation.** Three available OpenAI model assignments: gpt-6.3-astra, gpt-6.2-sol and gpt-6.1-terra, requested medium reasoning. Each completed one guided and one minimal arm in fresh contexts, B01–B10 sequentially; 60 submissions, 660 claim decisions, six contexts, not 60 independent analysts. Original pilot not pooled. Model aliases are assignments, not verified serving snapshots; sampling, token cost and controlled latency unavailable.

| Assigned model / arm | Labels correct / 110 | Strict supported positive / 48 | Unsupported positive / 48 | Incorrect scoped negative | Confirmed graph strict precision | Topology-only precision |
|---|---:|---:|---:|---:|---:|---:|
| Astra guided | 108 | 47 | 1 | 0/34 | 36/36 | 36/36 |
| Astra minimal | 109 | 48 | 0 | 0/35 | 36/39 | 36/39 |
| Sol guided | 109 | 48 | 0 | 0/35 | 36/36 | 36/36 |
| Sol minimal | 109 | 48 | 0 | 0/35 | 36/39 | 36/39 |
| Terra guided | 109 | 47 | 1 | 0/35 | 0/36 | 36/36 |
| Terra minimal | 109 | 47 | 1 | 0/35 | 0/39 | 36/39 |

- Guided: 326/330 (98.79%); minimal: 327/330 (99.09%). Difference -1 decision, not causal evidence. Overall 653/660 labels (98.94%), 285/288 strict supported-positive recall, 3/288 strict unsupported positives, all B04 draft-present citation omissions, not simulator-false claims. No confirmed hidden-false claims; no incorrect scoped negative (0/209); 156/156 reference unknowns recalled, all 36 hidden-true but unobservable decisions unknown.
- All six classified B10 draft-to-delivery linkage unknown vs reference scoped negative; repeats original pilot. Retain key; canonical denied path may be scoped-negative, alternate paths unknown. Separate link from actual action state.
- Astra guided returned one empty B04 delivery status, preserved and counted incorrect (invalid). No imputation.
- Strict graph precision guided 72/108 (66.67%), minimal 72/117 (61.54%); topology-only guided 108/108, minimal 108/117 (92.31%). Terra cited child but not both endpoints; zero strict matches despite matching canonical topology. This is citation completeness, not zero graph reasoning.
- Strict negative pointer diagnostic: guided 0/89, minimal 90/90. Guided used equivalent dot paths; post-lock format-only normalization: guided 89/89, minimal 90/90. Citation-format confound, not model capability difference.
- Guided zero wrong-scope graph nodes/edges; minimal 12 wrong-scope nodes and 11 wrong-scope edges, including B09 unrelated records. Some explicitly annotated off-scope; do not equate contextual records with fabricated events or target attribution.

## Protocol and limitations
Original masked evidence bytes, key, graph and truth pinned in response-manifest.json. Minimal instructions in neutral-instructions.md; guided contexts received original per-condition instructions.md in release/case-011-blind-review.zip. legacy-prompt.txt is archival comparison only. Same claims, template, evidence, verifier; guidance, definitions and citation syntax differ. Minimal is not unguided free response. Fresh contexts did not inherit the chat; instructed to avoid all other source/key/output. Shared workspace, instructional not security isolation; fixed order, possible carryover. No independent adjudication, randomization, repetitions, cross-vendor models or population inference. Some timing fields approximate/output-generation-only. Raw responses preserved. The scoring code copies the prior scorer, with explicit invalid-label handling and separate post-lock sensitivity analysis. 
Run from this directory: python score_benchmark.py --output /tmp/case011-multi-model.json; compare with scores.json.
Next: identical response/citation requirements; randomized order; independent adjudication; replicated fresh contexts across vendors. See [Case 012](../../../case-012-missing-evidence/README.md).
