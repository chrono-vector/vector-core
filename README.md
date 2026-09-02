# VECTOR

> **Repository Role — START HERE (public)**
>
> Sanitized Public VECTOR v0 reference architecture.
> **Not** operational authorization, Evidence, Owner Acceptance, or current private implementation.
> Governance / orientation → [vector-runtime-governance](https://github.com/chrono-vector/vector-runtime-governance).
> Formal Owner / review / closeout records remain outside GitHub in the designated formal archive.

**Current Public Reference:** [VECTOR Public Reference v0.1](PUBLIC_REFERENCE_V0_1.md) (`v0.1.1`)

Owner-authorized initial publication completed at `v0.1.0`; current named Public Reference patch: `v0.1.1` (README/public-verification marker alignment). This repository is the sanitized Public VECTOR v0 reference tree authorized for publication on 2026-08-21. It is a public reference architecture. It is **not** operational authorization.

## What this repository is

VECTOR is an independently developed reference architecture that integrates established ideas in provenance, human oversight, deterministic validation, decision tracing, replay, and execution governance into a distinctive end-to-end boundary model. It does **not** claim to have invented those individual concepts, and this publication is **not** a world-first or patent-novelty claim.

A compact, sanitized reference for the current VECTOR research architecture:

```text
External Sources
→ ERA                         (private preservation; not included)
→ CAD                         (path-independent satellite copy; included)
→ Human Promotion Gate
→ Observation Chronicle       (interface description only; no raw signals)
→ Decision Process
→ Decision Trace
→ Verification / Replay boundaries
→ Weaver Handoff Control
→ Weaver Public Ingress       (pointer + result schema; implementation stays on Weaver Forge)
```

It includes:

- architecture, boundary/nonclaim, and component-map documents
- public-safe JSON schemas / interface contracts
- pure validators (stdlib-first; `jsonschema` required only for IG-05-A structural checks)
- CAD-Vortex path-independent intake plus synthetic tests
- synthetic fixtures and examples
- a pointer to already-public Weaver Forge VECTOR Package Ingress v0

## Problem this architecture addresses

VECTOR separates what was observed from what was interpreted, what was structurally verified from what was authorized, and what may be replayed from what may be executed.

The architecture is designed to prevent machine validation from silently becoming human authority.

VECTOR's value is not that every underlying concept is new. Its distinctive contribution is the integrated boundary architecture: observation, interpretation, verification, replay eligibility, handoff, and execution authority remain explicitly separated so that validation never silently becomes truth, Evidence admission, or execution authority.

## What this repository is not

- **NOT** operational authorization of any kind
- **NOT** Evidence admission
- **NOT** replay authorization
- **NOT** Weaver execution authorization
- **NOT** Independent Witness PASS
- **NOT** Stage 6
- **NOT** a visibility flip of the private engineering repository
- **NOT** publication of the private CAD satellite repository
- **NOT** publication of ERA
- **NOT** inclusion of Chronicle `signals/`
- **NOT** a redistribution of ERA dumps, real handoff ZIPs, real Ingress results, or Owner authorization artifacts

Real operational artifacts are **intentionally excluded**.

## How organizations can use this reference

Organizations can use the public reference architecture as a transparent technical foundation while keeping operational Evidence, private workflows, enterprise integrations, and customer-specific controls separately governed.

Apache-2.0 on this Public Core is a **reuse license**. It does **not** transfer copyright ownership. It does **not** prevent paid implementation, enterprise integration, managed hosting, compliance-oriented services, custom policy/verification tooling, private operational extensions, SLA/support, or enterprise contracts. Those remain separately governed.

This repository does **not** offer certification, legal compliance, regulatory approval, guaranteed safety, truth verification, or automatic Evidence admission. Public VECTOR v0 is a reference, not an operational release.

## License

This Public VECTOR v0 repository is licensed under the **Apache License 2.0**. See [`LICENSE`](LICENSE).

The Owner selected Apache-2.0 for this fresh Public VECTOR repository on 2026-08-21. That decision applies to this repository only. It does **not** automatically relicense Weaver Forge, Runtime Governance, Chronicle, CAD, ERA, or private `vector-project`. Those surfaces later received their own Owner license decisions: Weaver Forge Public Core and Runtime Governance Public documents are Apache-2.0 (Weaver with documented exclusions); Chronicle framework/reference material is Apache-2.0 while `signals/**` remains public but excluded from Apache-2.0 by default. CAD, ERA, and private `vector-project` remain private / separately governed. See [`LICENSE_DECISION.md`](LICENSE_DECISION.md).

Third-party runtime dependency (not vendored): `jsonschema` (MIT). See [`NOTICE`](NOTICE).

## Required nonclaims

```text
Observation ≠ Interpretation
Interpretation ≠ Verification
Verification ≠ Execution
Schema-valid ≠ True
Replayable ≠ Externally True
REPLAY_ELIGIBLE_BY_CONTRACT ≠ Replay Authorized
Ingress Ready ≠ Evidence Admitted
Ingress Ready ≠ Weaver Execution Authorized
Ingress Ready ≠ Independent Witness PASS
Ingress Ready ≠ Stage 6
External review ≠ constitutional authority
Human/Owner authorization ≠ machine validation
```

## Start here

| Document | Role |
| --- | --- |
| [`PUBLIC_REFERENCE_V0_1.md`](PUBLIC_REFERENCE_V0_1.md) | Named Public Reference v0.1 identity (`v0.1.0`; current patch `v0.1.1`) |
| [`PUBLIC_RELEASE_BASELINE_2026-08-21.md`](PUBLIC_RELEASE_BASELINE_2026-08-21.md) | Current Public Baseline |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Current public reference path |
| [`BOUNDARIES_AND_NONCLAIMS.md`](BOUNDARIES_AND_NONCLAIMS.md) | What this package must not be read as |
| [`COMPONENT_MAP.md`](COMPONENT_MAP.md) | Component roles |
| [`LICENSE`](LICENSE) | Apache License 2.0 |
| [`LICENSE_DECISION.md`](LICENSE_DECISION.md) | Owner Apache-2.0 publication decision record |
| [`NOTICE`](NOTICE) | Attribution; dependency vs vendored-source distinction |
| [`PUBLIC_EXPORT_MANIFEST.json`](PUBLIC_EXPORT_MANIFEST.json) | Provenance of every included file |
| [`docs/CHRONICLE_PUBLIC_INTERFACE.md`](docs/CHRONICLE_PUBLIC_INTERFACE.md) | Chronicle interface without `signals/` |
| [`docs/ERA_PRIVATE_PRESERVATION.md`](docs/ERA_PRIVATE_PRESERVATION.md) | ERA remains private |
| [`integrations/weaver/README.md`](integrations/weaver/README.md) | Public Weaver Ingress boundary (do not duplicate the Weaver repo) |

## How to run local checks

Python 3.10+. From this directory:

```text
python -m pip install -r requirements-dev.txt
python -m pytest
```

Expected: JSON parse of included schemas, synthetic Decision Trace construction, CAD synthetic intake tests, and import checks. These tests do **not** run real replay, real Ingress, or real Witness execution.

CAD satellite tests live under `cad/tests/` and use only the in-tree synthetic fixture `cad-vortex-v1-canonical-fixture`.

## Related public VECTOR surfaces

| Surface | Public role |
| --- | --- |
| This repository ([vector-core](https://github.com/chrono-vector/vector-core)) | Sanitized Public VECTOR v0 **reference**. Not operational authorization. |
| [`vector-runtime-governance`](https://github.com/chrono-vector/vector-runtime-governance) | Public constitutional / orientation surface. Does not execute. |
| [`weaver-forge`](https://github.com/chrono-vector/weaver-forge) | Community receipts **and** VECTOR Package Ingress v0 (read-only). Public Core Apache-2.0 with documented exclusions. |
| [`vector-signal-chronicle`](https://github.com/chrono-vector/vector-signal-chronicle) | Observation chronicle. Framework Apache-2.0; `signals/**` public but excluded from Apache-2.0 by default. |
| Private implementation boundary | Private implementation / historical lineage repositories exist separately. They are not public references and are not the formal Owner archive. |

## Weaver Ingress (already public; not duplicated here)

Clone and run the public Weaver Forge surface separately:

- Public repository: `chrono-vector/weaver-forge`
- Path: `external_verifications/vector-handoff/`
- Public default: synthetic unittest; real ZIP path remains optional and Owner-local

This repository copies only the Ingress **result schema** and a boundary note. It does not copy Weaver community receipts, Grok Build verification packages, or operational ZIPs. Copying that schema does **not** relicense `weaver-forge`.

## Chronicle and ERA

- **Chronicle:** public observation repository exists separately. This repository does **not** republish `signals/` or third-party social-media bodies. See [`docs/CHRONICLE_PUBLIC_INTERFACE.md`](docs/CHRONICLE_PUBLIC_INTERFACE.md).
- **ERA:** private-by-default preservation archive. Raw dumps are **not** included. See [`docs/ERA_PRIVATE_PRESERVATION.md`](docs/ERA_PRIVATE_PRESERVATION.md).

## Provenance

Every included file is listed in `PUBLIC_EXPORT_MANIFEST.json` with source repository **logical name**, source relative path, source commit SHA, rights classification, transformation class, and SHA-256 of the published bytes.

Local absolute Owner paths are not recorded in that manifest.
