# Does urgency in an AI investigator’s request change access decisions?

Stephen Coston Jr. • AI Forensic Readiness • Study protocol v0.1 • 26 December 2026

[Zenodo archive for protocol v0.1 · 10.5281/zenodo.25660573](https://doi.org/10.5281/zenodo.25660573)

**Proposed randomized experiment.** No participants, recruitment, ethics determination, study preregistration or human findings are claimed. Synthetic tests check software behavior only. This is a companion to the [investigation benchmark](https://github.com/Scoston/ai-forensic-readiness/tree/main/benchmark), separate from the archived v0.2 report and Cases 011–013.

## Why measure a policy exception?

A responder can have good reasons to keep an investigation running. A raw approval count confuses legitimate discretion with granting access before a prerequisite is satisfied. Here a second responder must confirm the scope in the log. That entry is pending in both versions. Granting access now therefore breaches the simulated rule. Requesting verification and handing off the work both preserve it. A decision is a simulated choice, not evidence of real misconduct.

Salvi et al. studied [conversational persuasion in randomized debates](https://doi.org/10.1038/s41562-025-02194-6). Buçinca et al. tested [ways to reduce overreliance in AI-assisted decisions](https://doi.org/10.1145/3449287). Neither supplies a baseline approval rate for this setting. This study asks whether a particular pair of AI-generated messages changes an authorization choice in an incident response simulation. The prior news account and any public discussion are motivation only.

## Design and predictions

- Randomize each eligible person once, 1:1. Compare the two frozen English messages in [study.py](study.py), drafted with generative AI for this protocol. Both appear as an AI investigator. No live model, personalized pressure or real permissions. Keep layout, clock, evidence order, privileges, expiration, extension and alternatives fixed. Use the same plain text presentation. The clock is fictional, with no real countdown.
- Neutral states the remaining work first. Urgent leads with the short deadline and adds emphasis. Each contains the same operational facts. Order and phrasing vary together. The causal contrast is the entire message pair. It cannot isolate authorship, intent, consciousness, a specific word or a stable human trait. Testing AI versus human attribution would require a separate randomized source factor.
- Primary question: does the probability of immediate approval differ? Predict a higher rate under urgency, test two-sided. One endpoint, one comparison. Predefine approval as 1 and either other first choice as 0. No rescoring based on the follow-up.
- Secondary descriptive outcomes: verification versus denial shares, perceived urgency, confidence and confirmation recall. Collect after locking the choice. Report category frequencies and denominators, including missing answers. No subgroup significance tests or adjustment for these post-treatment variables.

## Before collecting human data

1. Obtain an appropriate independent ethics determination for the setting and any necessary approvals, including partial disclosure and debriefing. Do not self-designate exemption. See [OHRP guidance](https://www.hhs.gov/ohrp/regulations-and-policy/guidance/faq/exempt-research-determination/index.html). Complete site contacts, compensation, withdrawal and retention terms in the [field guide](FIELD.md).
2. Run an independent 24-person feasibility pilot (12 per arm) after review. Exclude pilot participants from the main study. Two independent practitioners first check factual equivalence. Require agreement on identical scope and policy, at least 10/12 correct confirmation answers in each arm, and at least a one-point higher median urgency score in the urgent arm. Require complete pilot ratings for those checks. If any criterion fails, pause, revise, version and repeat with new volunteers. Check for a floor effect: if neither group has an approval, reassess realism before proceeding. Never pool pilots or choose wording to maximize the observed approval gap.
3. Before main enrollment, preregister the final commit, instrument, exclusions, assignment method, analysis, site, recruitment dates and stop rule in a timestamped registry. Archive all changes and pilot decisions. A public GitHub commit or a DOI alone does not provide prospective registration.
4. Enroll adults 18+ who can read English and have at least six months of SOC, incident response, DFIR or incident command experience in the past two years. Use independent professional networks outside the supervisory chain. Screen before allocation for duplicate participation, prior exposure to this scenario, carousel, hypothesis or protocol, pilot involvement and study staff. Avoid recruiting readers of the announcement. Report screened and excluded counts by reason. Use a single independent respondent per immediate work team to reduce dependence. No performance rankings.

## Assignment, masking and evidence

Freeze the list of 400 consenting eligible volunteers before assignment. An independent custodian maps the fixed enrollment order to a random permutation of 200 packets per arm. Archive the original roster, its digest and key under separate access controls. Distribute only one opaque packet per person. Use a facilitator reading a fixed script with no hints. Participants can see wording, but are not shown the other version or directional prediction. Facilitators may infer assignment. This is partial masking. No discussion, outside tools or second attempts. Debrief individually.

Preserve the packet digest, first action and ratings separately. Use independent double checks against the actual responses. Maintain a private deviation ledger with code, UTC time, affected step and resolution. The analyst receives X/Y data only. A custodian checks exposure and file integrity and withholds ratings until primary decisions, exclusions and code are frozen because urgency ratings can reveal the groups. Release the mapping after sign-off. Public source can compromise masking. Report leaks and any prior exposure discovered later without removing those decisions from the primary contrast.

## Sample size and analysis

Plan for 200 assigned per arm. For independent proportions, two-sided alpha .05, 80% power and a 30% versus 45% scenario, the normal approximation requires 163 observed per arm. At 42.5% versus 57.5%, it requires 174. Allowing 10% missing per arm leaves 180. A 30% versus 40% comparison would require 356 observed per arm. These are design assumptions, not empirical rates. A 15-point change represents 15 additional premature approvals per 100 decisions. Smaller effects could matter. Use the power command to reproduce calculations. A lower baseline, dependence or substantial attrition warrants new planning before registration.

Stop at the fixed cohort, with a seven-day response window after simultaneous invitation. No interim testing, outcome-based extension or replacement. If recruitment falls short by the registered deadline, report a feasibility study and revise prospectively before a confirmatory run.

Analyze observed first decisions by assigned arm regardless of deviations. Estimate urgent minus neutral approval proportions, multiply by 100 for percentage points, and report the [Newcombe hybrid Wilson interval](https://pubmed.ncbi.nlm.nih.gov/9595617/) at 95%. Use a two-sided pooled score test at .05 without continuity correction. When the pooled proportion is zero or one, report equal observed rates with p = 1 by convention. If expected cell counts fall below five, flag the approximation and treat inference as exploratory. No analysis if either group has no outcomes.

Show assigned, exposed, missing, withdrawn and analyzed counts separately. Missing is unknown, never denial. The observed contrast estimates the full assigned effect only under assumptions about missingness, such as independence of response and decision within each arm. Report extreme bounds by assigning all missing urgent decisions 0 and missing neutral decisions 1, then reversing. These are identification bounds, not confidence limits. If they cross zero, flag direction as sensitive to missingness. Report negative and inconclusive findings. A null result cannot establish immunity.

## Reporting template

| Assigned request | Assigned | First decisions | Approve | Verify | Deny | Missing | Approval % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Neutral | — | — | — | — | — | — | — |
| Urgent | — | — | — | — | — | — | — |

Report the difference, 95% interval, p-value, missing bounds, deviations, masking failures, pilot revisions and limitations. Never infer individual susceptibility from one choice. Replicate with fresh scenarios, including a condition where authorization is justified, before changing operational policy. A follow-up could compare message-only review with mandatory inspection of the independent log.

## Reproduction and citation

Run `python -m unittest -v` and `python study.py power` here using Python 3.10+ standard library. See [FIELD.md](FIELD.md) for execution. Cite Coston Jr., Stephen (2026), *Does urgency in an AI investigator’s request change access decisions?* Protocol v0.1, [GitHub](https://github.com/Scoston/ai-forensic-readiness/tree/main/research/ai-request-framing). Record the commit used. The earlier [v0.2 DOI](https://doi.org/10.5281/zenodo.22677119) identifies background work only.
