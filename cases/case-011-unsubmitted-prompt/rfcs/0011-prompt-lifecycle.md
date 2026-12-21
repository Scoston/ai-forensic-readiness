# RFC 0011 — Evidence-backed prompt lifecycle (proposed; number provisional)

Upstream envelopes `0.1.0-draft` and `0.2.0-draft` have `ai.instruction.received` but no explicit draft, submission attempt, or model completion types. Because `additionalProperties: false` constrains the envelope, simply adding fields will break strict validation. The separate `case-011-event.schema.json` is a synthetic-only experimental subset, not a drop-in replacement. The 0.2 profile already has evidence_refs, evidence_quality, request ID and clock uncertainty; reuse these concepts rather than inventing parallel equivalents where possible. The new profile retains evidence refs, source record hash and capture quality. Existing OCSF/OTel converter compatibility remains unvalidated for this experimental profile.

| Proposed change | Investigation question / requirement |
|---|---|
| `ai.draft.saved`, `ai.draft.discarded` | Composition and local discard are distinct from provider receipt. Never emit received from draft storage. |
| `ai.submission.attempted` | Client dispatch/attempt does not imply acceptance. |
| `ai.instruction.received` | Constrain semantics to independently evidenced receipt at the specified boundary; retain boundary and message identity. |
| `ai.model.completed` | Separate accepted content from completed inference; no claim about hidden reasoning. Production profiles should also model start, failure and cancellation. |
| `lifecycle` | Scoped account/conversation/session, draft ID/revision, exact content digest, attempt/message/run/request/receipt IDs, raw parent record ID, source and sequence; source-specific requirements. |
| Coverage sidecar | Time range, source, scoped completeness, collection basis and observed counts. Production: collector identity/signature, gaps, sampling, expected sequence, scope inventory and clock uncertainty; distinguish missing, unsupported, redacted and unavailable. |
| AIRG status | Explicit supported correlations vs unknown edges; require raw references, matching scope/IDs/digests, and no invented nodes. |
| Identity | Account/session is not individual attribution. Separate asserted and verified identities, authentication evidence, delegation, confidence and competing hypotheses. |

**Normative candidates:** Do not convert drafts to received instructions. A text hash match alone MUST NOT establish submission lineage. A positive downstream receipt MUST NOT backfill upstream intent. A missing record MUST remain unknown absent evidence of source coverage and scope. Authorization MUST NOT imply execution; success MUST NOT imply delivery. A confirmed graph edge denotes observed correlation, not necessary causation. Preserve raw provenance, avoid implicit ordering from timestamps alone.

**Compatibility:** Legacy export omits new types and lifecycle metadata rather than mislabeling them; record losses in a projection report. Legacy consumers must not assume the export is complete. Add a versioned profile after review; retain existing case manifests and fixtures. Existing `ai.tool.failed` with denied outcome and `ai.state.changed` with destination evidence are provisional mappings; consider explicit `ai.tool.denied` and `ai.destination.receipt` in a future version. Map to OCSF/OTel only after checking current version semantics; preserve nonstandard lifecycle attributes and report losses. No mappings are claimed as compliant.

**Privacy:** Prefer selective retention, least privilege, encrypted evidence stores and legal holds. Avoid routinely collecting unsubmitted drafts; document purpose and consent/authority. Hashes of low-entropy prompts are not anonymization; consider keyed digests with controlled verification and retain original bytes only when justified. Define retention and purge obligations separately from operational discard. Raw/source clock plus offset, uncertainty and collector timestamp are needed in real deployments.

**Acceptance gates:** external reviewers reconstruct without generator; schema and cross-source semantic validation; legacy loss accounting; versioned real-product tests; privacy review; independent collection and chain of custody; negative controls and coverage attestation. This document is an experimental RFC in the case directory; not an adopted normative change.

**Evidentiary non-transitivity (proposed):** an observation at one lifecycle boundary cannot establish an observation at a different boundary unless the relevant transition is supported by scope-matched records. Evidence may independently establish downstream activity despite a missing upstream link. This is a proposed forensic inference constraint, not a claim of originality or mathematical theorem.
