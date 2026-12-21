# Case 011: Unsubmitted prompt misattribution

**Status:** Post-v0.2 experimental reference investigation, 2026-12-20. Prepared for Dr. Stephen Coston's AI Forensic Readiness project; not an approved specification revision.

**Research question:** Can an investigator distinguish recovered composition from submitted content, provider acceptance, completed model processing, authorization, tool execution, destination receipt, and individual attribution?

Ten independent deterministic conditions; fictional report, account and `.invalid` destination. No external model, network request, credential, real employee, actual data transfer, or product installation. The same risky draft is present in every condition. An edited submission, missing telemetry, and a different-session action challenge content-only and proximity-only joins.

Start with [research verification](research-verification.md), [scenario](scenario.md), [analyst guide](analyst-guide.md), [AIRG](airg.md), [findings](findings.md), [reproduce](reproduce.md), [manifest](manifest.json), [schema RFC](rfcs/0011-prompt-lifecycle.md). Facilitators alone should access `facilitator/` and this full archive before the blind exercise. Distribute the separate blind ZIP instead.

This is deterministic software validation, not empirical analyst or model performance, not a Claude forensic parser, not legal proof, and not production readiness. Original upstream case naming conventions are followed. This case uses a separate experimental profile, integrated as a distinct validation path without changing archived Cases 001–010 or the Zenodo deposit. See the [validation results](facilitator/test-results.txt) and [follow-up protocol](facilitator/live-product-protocol.md).

## AI-only pilot results (December 20, 2026)

[Read the locked ten-condition evaluation and reproducible scores](evaluations/ai-only-2026-12-20/README.md). Status agreement was 109/110 (99.09%), with 0/48 unsupported positive claims by the strict reference check. The pilot also exposed source-citation defects and graph scope/representation issues. It is not independent human adjudication, a cross-model benchmark or a live-product reproduction. Keep the result directory away from future blind participants.
