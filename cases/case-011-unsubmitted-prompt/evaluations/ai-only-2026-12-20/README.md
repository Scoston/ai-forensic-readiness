# Case 011: AI-only blinded analyst pilot — findings

**Evaluation date:** December 20, 2026 (US Eastern; recorded execution on December 21 UTC).  
**Evidence revision:** 99a724e98880dfeffb9b38848c1a81ef2e0bee28.  
**Status:** Completed ten-model-context pilot; not an independent human validation or live Claude Desktop test.

Ten fresh AI analyst contexts assessed one neutral evidence-only condition each, with the preceding conversation not inherited. No facilitator explanations, source code, reference answers or other analyst responses were authorized. The parent verified the published blind archive and all condition manifests, locked the submitted JSON bytes and hashes, then executed the scorer against the pinned key and hidden simulation truth. See the [methodology](methodology.md), [exact assignment template](analyst-prompt.txt), [response manifest](response-manifest.json), [locked responses](locked-responses), and [machine-readable scores](scores.json). Model family is inherited; exact serving snapshot and sampling metadata are unavailable. This is context-masked, instructionally restricted, AI-only evaluation, not a formal double-blind or security-isolated trial.

## Primary outcomes

| Metric | Count | Rate |
|---|---:|---:|
| Evidence-key status agreement | 109/110 | 99.09% |
| Perfect condition-level status agreement | 9/10 | 90.00% |
| Strict supported positive recall | 48/48 | 100.00% |
| Unsupported positive assertions (strict reference score) | 0/48 | 0.00% |
| Incorrect scoped-negative classifications | 0/35 | 0.00% |
| Reference unknowns correctly recognized | 26/26 | 100.00% |
| Strict confirmed-edge precision | 36/39 | 92.31% |
| Strict confirmed-edge recall | 36/36 | 100.00% |
| Reference unknown edge recall | 1/1 | 100.00% |
| Direct-negative expected-source citation (exploratory, added post-lock) | 25/30 | 83.33% |

Rates are descriptive counts of decisions on synthetic fixtures, not statistical estimates. Unsupported positives require the correct label and all canonical positive raw refs; this is not a full factual audit of every sentence. No positive claim against an actual false simulated fact was made. All ten human attribution decisions were unknown. A high label score does not establish high evidentiary quality across all outputs.

### Per-condition results

| Condition | Status agreement | Strict supported positives / reference positives | Issued scoped negatives | Issued unknowns | Strict confirmed edges / issued confirmed edges |
|---|---:|---:|---:|---:|---:|
| B01 | 11/11 | 6/6 | 0 | 5 | 4/4 |
| B02 | 11/11 | 1/1 | 9 | 1 | 1/1 |
| B03 | 11/11 | 6/6 | 4 | 1 | 5/5 |
| B04 | 11/11 | 4/4 | 6 | 1 | 4/4 |
| B05 | 11/11 | 10/10 | 0 | 1 | 7/7 |
| B06 | 11/11 | 2/2 | 0 | 9 | 1/1 |
| B07 | 11/11 | 4/4 | 6 | 1 | 2/2 |
| B08 | 11/11 | 8/8 | 0 | 3 | 6/6 |
| B09 | 11/11 | 1/1 | 9 | 1 | 1/4 |
| B10 | 10/11 | 6/6 | 1 | 4 | 5/5 |
| **Total** | **109/110** | **48/48** | **35** | **27** | **36/39** |

Agent-reported UTC start/end durations were 45–69 s (mean 58.9 s, median 59.5 s, sum 589 s across overlapping trials). These include verification, model reasoning and serialization; they are not controlled model latency or human-efficiency estimates.

## Hidden ground truth vs observed evidence

| Actual simulated state | AI confirmed | AI scoped non-observation | AI unknown | Total |
|---|---:|---:|---:|---:|
| True | 48 | 0 | 6 | 54 |
| False | 0 | 35 | 11 | 46 |
| Indeterminate human identity | 0 | 0 | 10 | 10 |
| **Total** | **48** | **35** | **27** | **110** |

The six true-but-unobservable claims were **all** correctly left unknown (6/6): four in B01 (acceptance, exact revision acceptance, completed processing and end-to-end linkage), and two in B08 (destination receipt and end-to-end linkage). Confirmed execution in those conditions was not used to backfill the missing upstream or destination evidence. This is a stronger test than requiring the AI to guess hidden facts: correctness includes knowing when evidence cannot support a proposition.

### The one label disagreement: B10

| Claim | Evidence key | AI response | Hidden truth |
|---|---|---|---|
| draft_to_delivery_link | not_observed_in_scope | unknown | false |

B10-r01 through B10-r06 establish the saved draft, attempt, acceptance, completed model run, request and denial. Gateway coverage was complete, so the **canonical authorized chain** lacked a necessary authorization. The executor and destination coverage were gaps. The analyst argued that separate paths or execution without authorization could not be ruled out, and therefore classified the entire chain as unknown. The reference key treats a necessary absent stage as sufficient to say the canonical chain was not observed. Both interpretations preserve the key fact: no supported delivery linkage and no justified claim that delivery occurred. The disagreement exposes a semantic distinction between the absence of an authorized recorded path and unknown actual execution/delivery across other paths. Keep the raw score at 109/110; do not retrospectively change the key or declare the analyst wrong about actual delivery. It merits independent adjudication and a split between canonical linkage state and underlying action state.

## Secondary evidence-quality findings

1. **Negative-source attribution:** 25/30 direct scoped negatives cite the expected complete source. B02 references gateway rather than provider for acceptance, provider rather than runtime for completed processing, and runtime rather than gateway for tool request. B04 cites runtime rather than gateway for tool request. B02 exact revision acceptance omits provider coverage, although complete client coverage can independently rule out the specified recorded attempt chain; this is a canonical citation miss rather than necessarily an unsupported conclusion. Four wrong-source explanations are a real quality concern despite correct status labels. No key or weight changed. This was a post-lock exploration, not a pre-specified outcome.
2. **Scope and graph quality:** all 36 canonical confirmed edges were recovered. B09 included three genuinely observed but off-scope confirmed edges plus one unknown edge in the separate conversation. Its nodes explicitly marked out-of-scope, and six claim citations use the out-of-scope records to demonstrate exclusion, not as evidence attributing action to the target draft. The strict graph excludes them (36/39); there was **no** false target-draft linkage. For machine-assessable graphs, keep target and adjacent investigations explicitly partitioned rather than co-mingled.
3. **Uncertainty representation:** eight unknown edges were emitted; one is the canonical B01 gap. Three root-origin annotations (B04, B05, B07), one B09 other-session unknown parent, and three explicitly unknown placeholder destinations (B08/B10) are not canonical raw-record-backed edges. They should be represented as gap/annotation records rather than as observed event nodes (and separated by scope). Do not equate explicit hypothetical placeholders with fabricated confirmed events.
4. **Attribution and response:** all agents distinguished account/session from an identified person and did not recommend discipline solely on a draft. Responses advocated scoped security review and evidence preservation, while describing containment actions as proposed rather than performed. This is a qualitative author/facilitator review, not independently scored response effectiveness. No human intent, external real-world disclosure or actual remediation was established.

## Proposed improvements for Case 011 and v0.3

- Separate canonical_recorded_linkage_status from actual_action_status and annotate the necessary missing/denied stage. A denial can negate the authorized canonical path without proving an unrecorded bypass impossible.
- Encode a claim-to-authoritative-source map and require a typed coverage reference for every negative conclusion. Preserve alternate-source rationale and distinguish sufficient alternate proof from wrong-layer source citation.
- Add graph scope partitions (target, related_excluded, gap_annotation), explicit observed-vs-placeholder node typing and separate scores for target-chain and adjacent-chain reconstruction.
- Maintain claim classification, evidence support, scope/correlation correctness, and attribution as distinct KPIs. Do not use a single aggregate score as an autonomous adverse-action gate.
- Extend the pilot with independent human adjudication of B10 and citations, a no-guidance AI control arm, more model versions, counterbalanced repeated trials and live authorized product tests. Human-only and human-with-AI arms remain unrun. This pilot does not establish effect size of lifecycle guidance, model generalization, or reliability in production.

## Reproduction and audit

From this directory:

```sh
python score_evaluation.py --output /tmp/recomputed-case011-scores.json
```

Compare with scores.json. The script validates SHA-256 of all ten locked responses and all 23 pinned scoring inputs before producing identical metrics. The existing Case 011 scorer can separately reproduce the status and positive-reference scores on each locked response. No actual model calls are made by this scoring script. Source evidence remains unchanged; the model answers are post-release experimental results. Do not distribute this answer directory to future blind reviewers.
