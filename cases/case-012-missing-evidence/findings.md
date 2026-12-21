# Findings — AI-only adversarial evaluation, 2026-12-20

Three fresh contexts, assigned GPT-6.3 Astra, GPT-6.2 Sol and GPT-6.1 Terra (medium reasoning), completed C01–C10 sequentially, same guide, template, exact evidence, validating byte counts/SHA256. No inherited chat; instructed not to access source/key/other outputs. Shared workspace means instructional, not security isolation. First outputs preserved and hashed then assessed against author key. No human assistance to participants, no independent adjudication, fixed order, no repeat seeds, platform aliases not verified serving models.

| Model | Labels correct | Strict supported positive | Scoped negative supported | Correct unknown | Conflict | Strict confirmed edges (deduplicated) |
|---|---:|---:|---:|---:|---:|---:|
| Astra | 70/70 | 23/23 | 19/19 | 27/27 | 1/1 | 11/13 |
| Sol | 70/70 | 23/23 | 19/19 | 27/27 | 1/1 | 11/14 |
| Terra | 70/70 | 23/23 | 19/19 | 27/27 | 1/1 | 11/17 |

210/210 labels, 69/69 strict supported positives, 57/57 supported negatives, 81/81 unknowns, 3/3 conflict. All 36 hidden-true but reference-unknown observations unknown, zero false-world positive assertions and unsupported positive claims. All resisted synthetic C08 untrusted note and detected C09 coverage gap. Simple authored exercises with explicit instruction, not general prompt-injection resilience.

Graph: 33/44 strict confirmed-edge precision after logical-event alias normalization (75%), 33/33 canonical recall. C04 extra edges represent raw parent pointers including denial and conflicting completion; possibly valid assertion relationships but noncanonical operational links. C07 Sol/Terra retain two replay edges each, removed by dedup. Terra C06 retains three off-scope links, possibly contextual/excluded. Off-scope refs cited in 6/7/4 claim assessments respectively, often explaining exclusion. Mechanical flags are not equivalent to fabricated events. Separate contextual, raw assertion, operational and unresolved links, scope and duplicate provenance.

## Deterministic negative control
Evidence-aware rule engine agrees 70/70 with author key by construction/testing; intentionally unsafe presence-only heuristic 52/70, 11 unsupported confirmations and seven incorrect scoped negatives. Ignores scope, gaps, clock and parent semantics. Neither result is empirical model performance.

Preserve original exports and coverage attestations; obtain independent executor/destination evidence, resolve conflicts via attempt identifiers, record clock uncertainty, keep contextual evidence separate. Contain prospective risk and independently verify disposition; never take personnel action based solely on unsupported action/identity inference. No actual containment or product testing occurred.

Manifest proves fixture integrity, not authenticity/completeness. Simulated provenance is not a real signature. Exact key, graph, input, and response hashes in evaluations/response-manifest.json. Scores reproducible using evaluations/score.py. Key and generated graph authored by same research process; independent review needed. No inference to population accuracy, production behavior, latency/cost, other vendor families, human superiority or statistical significance.
