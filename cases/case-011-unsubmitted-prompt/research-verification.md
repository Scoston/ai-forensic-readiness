# Research verification and provenance

Reviewed 2026-12-20. The research motivation is the December 20 Christmas forensic discussion: a draft might be misclassified as an actual insider action by an AI-assisted investigator. That is a hypothetical risk, not a reported employment incident.

## Source register

| Source | Finding supported | Access / limitation |
|---|---|---|
| Damien Attoe, *AI Forensics: When AI Becomes Evidence*, https://digital4n6withdamien.blogspot.com/2026/11/ai-forensics-when-ai-becomes-evidence.html | IndexedDB conversation drafts in `IndexedDB\https_claude.ai_0.indexeddb.leveldb`; `keyval-store` / Keyval object store; conversation-specific `chat-draft:<UUID>` and general `chat-draft:chorus-unified-composer`; update timestamps; possible historic revisions; draft does not establish submission or processing. | Full relevant article section retrieved on second review (2026-12-20), including the local cache and IndexedDB sections and limitations (rendered lines 146–263). Exact application build and raw images still not independently validated. November 2026 URL. |
| seif, *Claude Desktop Forensics on Windows: Key Artifacts and Their Forensic Value*, https://medium.com/%40seiferboado101/claude-desktop-forensics-on-windows-key-artifacts-and-their-forensic-value-44b3b573aa4e | Reports controlled marker and successive composer versions in Local Storage, and prompt fragments in IndexedDB. | Indexed article excerpt; different storage details, not an independent replication of Attoe's exact key format. |
| Luca Mercatanti, *Analisi forense di Claude: le tracce dell'AI sul computer*, https://luca-mercatanti.com/analisi-forense-claude/ | Summarizes Attoe's observations and extends analysis to other environments. | Indexed excerpt; secondary for the draft finding, not independent confirmation of the specific Windows draft format. |
| Coston, *AI Forensic Readiness* v0.2 repository, https://github.com/Scoston/ai-forensic-readiness | Reference case and schema conventions, provenance and gap treatment. | Read-only GitHub retrieval from main. Blob SHAs below, not commit SHAs. |

## Upstream snapshot references

- `cases/README.md`: `3946902ad9b65f4bfb3084b94b24f4bedf9768ba`
- `README.md`: `77ab5d551ec6851c2cb62d2f5e6d873946703854`
- `schemas/ai-investigation-event.schema.json`: `da38ce954f97bef31e584e6cd5e08dd935307d72`
- `cases/case-010-evidence-gap-exercise/scenario.md`: `061d4688fb1df5efbac618372da1bf54c0da017d`
- `cases/case-010-evidence-gap-exercise/airg.md`: `e85f196723a4116732b3919db7f9568f49237cae`
- `research/review-kit.md`: `66dcc18e3a7e9c118d94f9b446712494cd62874d`
- archived specification DOI: https://doi.org/10.5281/zenodo.22677119 (not a DOI for Case 011)

## Claim boundary

Only the reported local draft artifact pattern motivates this lab. All raw JSONL fields, lifecycle records, provider acknowledgments, runtime events, tool authorization, recipient receipts, coverage assertions, clocks and identities are invented. They are not asserted to exist in Claude Desktop or Anthropic APIs. The synthetic key `chat-draft:conv-Bxx` is illustrative, not a UUID or byte-level LevelDB serialization. No product-version or platform-general claim follows. No evidence was acquired from a real machine. Draft retention does not establish human authorship, whether text was pasted, synced or generated, or whether it was ever transmitted (including draft synchronization). Even a locally discarded draft is not evidence of server-side deletion.

## Required real-product follow-up (not performed)

Use authorized isolated test devices and fictional unique markers; record OS, build, install channel, app configuration, account, time synchronization, and collection tool versions. Acquire read-only copies of relevant IndexedDB/Local Storage LevelDB files including logs and manifests, preserving filesystem timestamps and hashes; record parser version and independently cross-check decoded values. Exercise type/no-submit, edit, discard, offline attempt, accepted submission, response, denial, tool result, restart, sync and deletion in separate fresh profiles. Capture only permitted traffic metadata and provider/export logs where available, plus independent tool and destination records. Capture baseline and post-state; avoid real secrets and network targets. Document retention, compaction, clock uncertainty, collection outages and unmatched identifiers. A missing provider record alone cannot establish non-submission. Repeat across versions before generalizing. Obtain privacy/legal approval before collecting actual drafts; avoid unnecessary content retention.
