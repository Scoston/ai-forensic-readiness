# Findings — deterministic synthetic tests

All ten fixed conditions and 70 authored evidence labels matched the reference implementation. Verified all 11 manifested files, repeatable bytes, schema and integrity rejection paths. The same case drives the seeded mutation campaign documented in [benchmark results](../../research/benchmark/README.md).

Key observations:
- D02 source forgery passes the outer acquired-byte manifest yet fails independently modeled checkpoint inventory; no execution confirmation.
- D03/D04 acquittal or attribution cannot be inferred from missing/changed upstream evidence; corroborated downstream observations remain.
- D05 replay changes multiplicity but does not imply two operational executions.
- D06 valid records can still be outside target scope; D07 self-rehashed unverified checkpoint cannot validate its own claims.
- D08 missing checkpoint is unknown, not evidence of no action; D09 conflicting checkpoints retained without majority vote.
- D10 fully matched inventory does not prove parent linkage, intent, or attribution.

Preserve originals, isolate suspect evidence copies, acquire independent source logs/checkpoints and trust-root records, validate sequence/epochs and chain of custody, adjudicate conflicts, and separately establish operational state and disposition. No live evidence acquisition, containment or legal conclusion occurred.

Limitations: author-built synthetic fixtures and oracle, one operation/epoch, simplified record-level hashing, modeled trust, no real signature, authorization, chain of custody or production guarantee. This first deterministic validation is not independent human or AI model performance; new model trial results are reported only if separately collected. Independent external review remains open.
