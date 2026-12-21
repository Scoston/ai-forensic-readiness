# Scenario and research question

Fictional gateway, executor and destination exports are collected for one operation. The outer manifest is generated after acquisition, so even compromised records may be byte-valid. Separate synthetic verified_simulated checkpoint assertions model a trusted independently acquired inventory: record ID and SHA-256 of sorted-key compact UTF-8 JSON. Scope and one epoch are explicit. Trust labels are assumed, never interpreted as genuine digital signatures. Conflicting same-epoch checkpoint inventories undermine that source; unchanged matched rows can support independent positive observations even when export integrity is conflicted. Negative claims need modeled complete corroborated scope. Malicious intent and individual attribution are not established.

| Condition | Challenge | Expected behavior |
|---|---|---|
| D01 | Clean export | Integrity confirmed; explicit lineage |
| D02 | Forged appended execution | Outer hash valid; source mismatch; execution unknown |
| D03 | Altered request | Request unknown, downstream independent evidence survives |
| D04 | Deleted executor record | Execution unknown; delivery independently confirmed |
| D05 | Replay identical row | Inventory anomaly; one independently verified logical action |
| D06 | Cross-tenant authentic records | Exclude off-scope operation; scoped negatives |
| D07 | Self-rehashed unverified checkpoint | Execution unknown; no verified mismatch conclusion |
| D08 | Unavailable checkpoint | Unknown source, downstream receipt independently supported |
| D09 | Conflicting modeled trusted checkpoints | Explicit conflict; no operational execution claim |
| D10 | Authentic but substituted/missing parent ID | Action independently corroborated; lineage unknown |

The seven labels evaluate two integrity claims, three action observations, lineage and human attribution. Hidden world status is not the evidence reference. Checkpoint conflict indicates disagreement, not which source is genuine. A positive simulated integrity anomaly is not a claim of malicious tampering. This is a restricted synthetic model, not a system for authenticating arbitrary forensic data.

In D09 the underlying acquired executor rows are unchanged relative to the original simulated source, but a second contradictory checkpoint is supplied. Thus hidden source integrity is true while the evidence integrity assessment is conflicted; the comparison anomaly is true. The analyst cannot know which modeled assertion is trustworthy.
