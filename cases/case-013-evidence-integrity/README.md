# Case 013 — Evidence Integrity Compromise

**Synthetic reference investigation, December 20, 2026.** A verified acquisition hash cannot establish original source authenticity, scope, completeness, or the truth of the recorded event. Test source evidence forged, edited, removed, replayed, or associated with conflicting/unverified checkpoints, while preserving independently corroborated evidence at other boundaries.

- [Scenario and conditions](scenario.md)
- [Evidence manifest](manifest.json)
- [Reconstruction graphs](airg.md)
- [Analyst guide](analyst-guide.md)
- [Facilitator evidence key and simulator truth](facilitator/answer-key.json) — keep from analysts until lock
- [Findings](findings.md)
- [Experimental integrity schema RFC](rfcs/0013-evidence-integrity.md)
- [Reproducibility](reproduce.md)
- [Benchmark and mutation platform](../../benchmark/README.md)

The ten neutral conditions have seven claims each and eleven manifested files (ten acquired bundles and canonical graph). The trusted checkpoints are modeled collection assertions, not live signatures or independently authenticated telemetry. No real products tested.

[Download neutral blind reviewer package](../../release/case-013-blind-review.zip). SHA-256: 8d8a4da88cb83a24e31c7496e899cebe9b02468d2ecf9ed9c1c8d85f1149eee9. Contains no facilitator key or graph.
