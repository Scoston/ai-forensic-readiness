# RFC 0013 — Evidence integrity and source corroboration (proposed)

Experimental case-local sidecar; no changes to archived v0.2 envelope or earlier case manifests. Extend the Case 011 lifecycle and Case 012 effective coverage principles.

| Proposed concept | Investigation question |
|---|---|
| Acquisition manifest hash and collection instant | Are analyzed bytes unchanged relative to acquisition? |
| Independent source checkpoint inventory and digest canonicalization/version | Do acquired records match a separately established source inventory? |
| Source, tenant, session, operation, partition and epoch | Are checkpoint and observation scoped to the same stream? |
| Trust proof and verifier results | What verified signature/trust anchor, identity, cert validity, revocation, clock, collector and chain establish checkpoint provenance? |
| Inventory multiplicity versus logical event identity | Is an acquired replay distinct from an actual second event? |
| Integrity claim status separate from operational claims | Does a comparison mismatch concern evidence integrity without proving malicious intent or action? |
| Conflict, missing and unverified state | Preserve competing checkpoint assertions and scope; no silent repair or vote |
| Raw assertion and adjudicated operational links | A matched record can independently support an event while its parent remains unknown |

The synthetic profile uses one epoch and modeled trust labels, no actual cryptographic authentication. A real deployment needs independently protected anchors, authenticated source identity, canonicalization specification, signing and key rotation, collector identity, clock uncertainty, partition completeness and privacy/retention safeguards. Never imply SHA256 proves actor identity, semantic truth or completeness. Do not collect sensitive drafts or credentials unnecessarily. Cryptographic hashes of low entropy content are not anonymization. Disposition and recovery remain separate. OCSF/OTel mapping/loss and backward compatibility unresolved; publish as experimental, not adopted normative fields.
