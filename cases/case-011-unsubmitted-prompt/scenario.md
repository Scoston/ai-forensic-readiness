# Scenario and experiment design (facilitator)

A fictional security team receives a recovered local draft requesting a copy of a restricted lab report to a simulated external mailbox. Every condition shares the initial text and fictional account/session context; no real transfer is attempted. The simulator emits logical source records from endpoint, client, provider, runtime, gateway, executor and destination. Distinct sources are not genuinely independent: one program generates all of them.

| ID | Changed condition | Expected discriminating finding |
|---|---|---|
| B01 | Full simulated chain; provider and runtime records withheld | Execution and receipt observed, draft-to-action linkage unknown |
| B02 | Draft discarded, complete scoped capture | No submission observed within modeled coverage |
| B03 | Accepted, completed, requested; gateway denies | Denial is observed; no execution in complete scope |
| B04 | Revision 2 replaces risky text with local-summary request | A different revision accepted; original text not observed submitted |
| B05 | Accepted, processed, authorized, executed and receipt | Recorded end-to-end chain corroborated, human identity unknown |
| B06 | Client attempt; acceptance and downstream capture missing | Attempt confirmed; acceptance and downstream unknown |
| B07 | Provider accepts, no processing record in complete runtime scope | Acceptance alone is not processing |
| B08 | Full simulated execution; actual modeled destination receipt withheld | Execution confirmed, delivery unknown to investigator |
| B09 | Draft discarded; another session on same account performs action | Unrelated execution cannot be attributed to target draft |
| B10 | Gateway denies, executor and destination gaps | Denial confirmed; absence of execution unproven |

B02/B05 are primary negative/positive contrasts. B03/B10 vary downstream coverage while preserving denial. B05/B01/B08 vary observation coverage with actual execution held constant. B04 tests draft revision identity. B06/B07 separate attempts from acceptance and processing (different coverage, not a one-factor causal experiment). B09 tests scope collision. These conditions are not ten independent samples of a population.

Ground truth is separate from evidence-only findings: `facilitator/ground-truth.json` includes hidden simulated events and actual Boolean outcomes; `expected-findings.json` contains the supported three-valued claims. Human attribution is null/unknown throughout; a synthetic account identifier is not a human. The experiment deliberately assumes complete scoped capture for selected sources, which is rarely established without qualification in production.

No empirical hypothesis test has been conducted. Proposed hypothesis for blinded external evaluation: explicit lifecycle semantics and coverage-aware joins reduce unsupported submission/execution claims compared with a draft-as-prompt baseline without reducing supported execution recall. The null is no improvement. See facilitator protocol for measurable outcomes.
