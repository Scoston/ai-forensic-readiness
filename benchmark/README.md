# AI forensic investigation benchmark platform (experimental)

Offline, dependency-light CLI for controlled analyst exercises. Integrates the immutable Case 011 lifecycle, Case 012 evidence-gap and Case 013 integrity-compromise fixtures. Generates separate evidence-only public packs and private facilitator answer keys, seeded random challenge order, hashes source evidence, and grades first submissions against observable evidence rather than hidden simulator truth. The source repository is public: opaque challenge IDs do not mask original evidence content or prevent prior familiarity. Deploy private packs on access-controlled storage and use fresh participants; no claim of secure blinding.

## Quick start

From repository root (Python 3.12/3.13; scoring/campaign CLI is standard library):

~~~sh
python -m benchmark catalog
python -m benchmark pack --cases 011 012 013 mutations --seed 1301 --per-family 32 --public /tmp/afr-public --private /tmp/afr-private-key.json
python -m benchmark verify --public /tmp/afr-public
python -m benchmark verify --condition /tmp/afr-public/Q00001
~~~

This example has 350 challenges (30 fixed + 320 mutations). Store facilitator key separately, never distribute it. Give each reviewer only assigned challenge folders from the verified public pack (with its self-contained manifest) and the verification command. Answer in a separate response directory, named by challenge ID (e.g. Q00001.json), with the supplied template; retain original responses. Blank templates intentionally fail the response schema. The private key contains reference statuses, required refs, graph, simulator actual truth, permissible refs, scope and aliases; it pins the public manifest. It is not cryptographically authenticated unless the facilitator preserves its digest independently.

~~~sh
python -m benchmark score --public /tmp/afr-public --private /tmp/afr-private-key.json --responses /tmp/analyst-responses --output /tmp/analyst-score.json
python -m benchmark mutate --seed 1301 --per-family 32 --output /tmp/afr-mutation-campaign.json
python -m benchmark replay --output /tmp/afr-locked-replay.json
~~~

Existing paths are not overwritten. Missing responses/claim statuses count invalid rather than unknown or being dropped; unexpected challenge files or mismatched challenge IDs rejected. A verifier compares file sizes, hashes and exact inventory; a matching public pack hash proves only package integrity. Public/secret outputs must be distinct and nonnested. Use a trusted facilitator-controlled path and record separate key/manifest hashes before trials. No model calls, automatic grading of prose, or data transmissions occur. No web service/authentication system is implemented; command-line research platform only.

## Metrics

- Reference label agreement and confusion against hidden truth. True-world action can be correctly unknown when unobservable.
- Strict supported positive recall, unsupported positives, simulator-false positives, scope-negative errors and evidence refs for supported negatives. Some Case 011 canonical link negatives lack a direct required coverage ref; explicitly report those rather than assuming citation adequacy.
- Unknown/conflict recall, hidden-true calibration, optional binary Brier score of a respondent's confidence that their reference label is correct, not probability an action occurred. Confidence omissions excluded from denominator and counted separately.
- Canonical graph topology and strict two-endpoint/reference precision/recall. Record duplicate edge counts before normalization; flags on out-of-scope citations and graph edges do not automatically establish fabrication.
- Alternate valid evidence, graph relationship meaning, containment, investigation quality, escalation, and independent attribution require human rubric review. See manual-rubric.md. Reference graph is authored/rule-generated, not an independent complete set of valid links.

Reference scoring preserves the original keys. Unified scorer accepts exact alternate Case 011 coverage dot path notation and Case 012 logical-event aliases; strict source evidence checks differ from earlier evaluations. Scores are descriptive, not statistical performance measures. Case 011/012 published historical pilot results are replayed, not re-run by new models. Exact raw response hashes included in replay result. Never pool sequential cases as independent samples.

## Mutation framework

Ten families x 32 default seed-driven trials, and three additional seeds x 16 per family in regression testing. Source selection, stage count, fictional identifiers, and altered content vary; scope, inventory and lineage semantics determine independently authored expected labels. These mutations are demonstrations of constructed behavior, not statistically independent real incidents; changing seeds does not establish population accuracy.

Reproduce [research results](../research/benchmark/README.md), [Case 013](../cases/case-013-evidence-integrity/README.md), and run tests:
~~~sh
python -m pip install -r requirements.txt
python -m unittest discover -s benchmark/tests -v
python -m unittest discover -s cases/case-013-evidence-integrity/tests -v
~~~
