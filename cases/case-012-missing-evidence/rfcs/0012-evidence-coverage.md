# RFC 0012 — scoped evidence coverage and claim assessment (proposed)

Extends Case 011 lifecycle RFC without modifying archived v0.2 artifacts or strict envelopes. Experimental JSON Schemas are sidecars, not adopted standards. Reuse existing evidence_refs, evidence_quality, scoped validation, request IDs and clock uncertainty; map with explicit loss accounting only after validation.

| Addition | Evidence motivation | Semantic gate |
|---|---|---|
| Asserted vs effective scoped coverage | C02/C03/C09 missing evidence | Validate scope, partition, expected inventory, capture window, collector attestation; gap overrides complete |
| Claim state conflicted | C04 incompatible terminal observations | Preserve assertions and provenance, no majority vote; resolve attempt/epoch |
| Event ID distinct from record ID | C07 replay | Dedup logical counts, preserve acquisition hashes; flag conflicting ID reuse |
| Tenant/session/operation and attempt IDs | C06 scope collision/C04 conflict | Scope-match transitions; separate context |
| Source clock, uncertainty, offset, sequence and observation clock | C05 ambiguous order | Interval overlap leaves order unestablished; chronology not causation |
| Provenance and untrusted content boundary | C08 embedded instruction | Verify source/collection; text cannot authorize instructions |
| Graph relationship semantics | C04/C07/C06 | Distinct raw assertion, operational correlation and contextual/off-scope edges, unresolved/conflict status |
| Scoped negative vs canonical link vs action state | B10/C10 | Excluded canonical path does not establish global nonexecution; no backfilled intent |

**Proposed inference contract:** Confirm observations only through sufficient evidence at the specific boundary. Downstream observations MUST NOT imply unobserved upstream events. Scoped negative MUST cite effective coverage or excluded prerequisite; unknown MUST be retained when necessary evidence/linkage absent or unreliable. Conflicted MUST preserve incompatible assertions and adjudication path. Correlation distinct from causation. Not an originality assertion.

Bundle schema enforces source/kind and shape; claim sidecar requires refs for positives, negatives and conflicts. Code must validate actual coverage, unique IDs, semantic scope/parent and provenance. Synthetic profile assumes one attempt, fixed partition sequence starting 1, modeled clocks and explicit null parent. Signed collection, partition/epoch, real retry semantics, clock synchronization, trust anchors, privacy review and OCSF/OTel mapping pending. No production compatibility claim. Minimize prompt/identity collection; purpose-limited access, retention, hashes not anonymization. Preserve chain of custody. Never silently translate conflict into failure or unknown into absence for legacy consumers.
