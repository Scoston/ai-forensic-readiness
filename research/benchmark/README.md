# Benchmark platform and integrity mutation campaign — December 20, 2026

Experimental deterministic results, not new AI performance. [Platform](../../benchmark/README.md) supports Cases 011–013 and seeded Case 013 mutations. Default 320 condition instances from ten mutation families, 7 claims each, seed 1301, 32 per family. Additional 480 cases (3 seeds x 16 per family) exercised in regression tests. Each case repeats controlled synthetic semantics with varied scope/IDs/source/stage, not independent real-world incidents.

| Implementation | Evidence-reference labels | Unsupported confirmations | Incorrect scoped negatives | Simulator-false confirmed |
|---|---:|---:|---:|---:|
| Evidence-aware rule engine | 2240/2240 | 0 | 0 | 0 |
| Unsafe presence-only heuristic | 1397/2240 | 457 | 386 | 260 |

The unsafe control intentionally assumes a readable package is authentic, event presence establishes action, missing means absence and co-occurrence establishes lineage. Its 843 disagreements (37.63%) demonstrate defects in that simplified heuristic, not measured error rates of any production system. Evidence-aware labels matched the authored expectations; this is implementation conformance, not a general guarantee. The rule engine and expectation semantics were co-designed, independent review is required.

Ten mutation families: clean, removed, altered, forged-into-empty-source, replay, missing checkpoint, untrusted checkpoint, conflicting checkpoint, scope collision, parent substitution. Actual truth and observable reference are distinct. The mutation generator randomizes selected stage, fictional identifiers and applicable source using a seed; variants are constrained and not full fuzz coverage.

[Campaign report](mutation-campaign.json) is machine-readable. [Locked response replay](locked-response-replay.json) demonstrates unified scores on earlier Case 011 and 012 locked submissions; no new model call for those files. Historic label counts agree with original reports. Graph/reference metrics differ by normalization/required refs and are not a replacement of old scores. Missing/invalid labels are not imputed. Containment/attribution judgement is independent-review rubric only.

External validation: blinded independent reviewers and cross-vendor model replication, controlled real-product telemetry, stable sampling settings, independently generated mutations, broader schema/provenance security, and randomized independent conditions.
