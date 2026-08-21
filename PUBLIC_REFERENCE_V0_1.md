# VECTOR Public Reference v0.1

**Status:** `PUBLIC REFERENCE RELEASE`  
**Human-facing name:** VECTOR Public Reference v0.1  
**Canonical Git tag:** `v0.1.0` (annotated; `vector-core` only)  
**Kind:** named, reproducible public reference baseline of the VECTOR architecture and public-core ecosystem  
**Not:** an operational deployment release

The Git tag `v0.1.0` identifies the authoritative vector-core release commit. Do not chase a self-referential commit hash inside this file.

---

## 1. Release semantics

VECTOR Public Reference v0.1 is a named and reproducible public reference baseline of the VECTOR architecture and its public-core ecosystem. It is not an operational deployment release.

Explicitly:

- reference release ≠ operational release
- release ≠ production-readiness guarantee
- release ≠ API stability guarantee
- release ≠ certification
- release ≠ regulatory approval
- release ≠ safety warranty
- release ≠ Stage 6 authorization
- release ≠ Evidence admission
- release ≠ Replay authorization
- release ≠ Weaver execution authorization
- release ≠ Witness PASS

Cloning or citing this named reference does **not** authorize operations.

---

## 2. Exact public ecosystem pins

| Surface | Public repository | Pin |
| --- | --- | --- |
| **vector-core** | [chrono-vector/vector-core](https://github.com/chrono-vector/vector-core) | Git tag `v0.1.0` on this repository (the commit that introduces this identity file) |
| **Weaver Forge** | [chrono-vector/weaver-forge](https://github.com/chrono-vector/weaver-forge) | `3893c1b035d374c361584f7a63ed646f4aaf2c93` |
| **Runtime Governance Public** | [chrono-vector/vector-runtime-governance](https://github.com/chrono-vector/vector-runtime-governance) | `8ea196072b4c27a3e756d7f9185ffa156d9be07b` |
| **Chronicle** | [chrono-vector/vector-signal-chronicle](https://github.com/chrono-vector/vector-signal-chronicle) | `077e80954a7f44211fd68e778c38b7b868e4bf43` |

Satellites are **not** co-tagged `v0.1.0`. Their identity for this named reference is the commit pin in this table.

CAD satellite repository, ERA, and private `vector-project` remain private and are **not** public pins.

---

## 3. Architecture summary

Public/reference flow:

```text
External Sources
→ ERA
→ CAD
→ Human Promotion Gate
→ Observation Chronicle
→ Decision Process
→ Decision Trace
→ Verification
→ Replay eligibility / replay authorization
→ Weaver Handoff Control
→ Read-only Weaver Ingress
```

- ERA remains private
- CAD remains private
- private `vector-project` remains private

A path-independent CAD copy exists inside vector-core. That copy does **not** un-privatize `cad-vortex`. CAD `accepted-for-structured-observation` is not Chronicle admission.

The detailed public map is [`ARCHITECTURE.md`](ARCHITECTURE.md). The component inventory is [`COMPONENT_MAP.md`](COMPONENT_MAP.md).

---

## 4. Core nonclaims

```text
Public Reference Release ≠ Operational Release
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
Release publication ≠ Stage 6 authorization
Release publication ≠ certification
Release publication ≠ regulatory approval
Release publication ≠ warranty of safety
```

Also:

- publication does not admit Evidence
- publication does not authorize Replay or Weaver execution
- Apache-2.0 does not transfer copyright ownership and does not license excluded/private layers

See also [`BOUNDARIES_AND_NONCLAIMS.md`](BOUNDARIES_AND_NONCLAIMS.md).

---

## 5. License model

Apache-2.0 is a **reuse license**, not a transfer of copyright ownership. This named reference does **not** broaden license scope.

### Public Core (Apache-2.0 where applicable)

architecture, protocols, schemas, validators, templates, synthetic fixtures/tests, public interfaces, reference implementations, reusable governance / reference docs

| Surface | License standing |
| --- | --- |
| vector-core | Apache-2.0 for this Public VECTOR repository |
| Weaver Forge | Public Core Apache-2.0, with documented exclusions |
| Runtime Governance Public | Apache-2.0 for Owner-authored documents in that repository |
| Chronicle | Apache-2.0 for Owner-authored framework / reference material; `signals/**` remains public but excluded from Apache-2.0 by default |

### Separately governed / private

- real Evidence
- real Replay outputs
- real Witness packages
- Owner operational authorization
- CAD
- ERA
- private `vector-project`
- enterprise / private operational tooling
- customer-specific integrations
- hosted / managed services
- human identity / signature material
- third-party copyrighted content
- Chronicle `signals/**` by default
- Weaver historical / evidence / third-party exclusions

Public visibility is not a license grant. Pinning a satellite commit is not a relicense of that satellite.

---

## 6. Originality positioning

Integrated accepted conclusions:

- `VECTOR_ARCHITECTURE_INDEPENDENTLY_DISTINCT_WITH_KNOWN_PRIOR_ART_COMPONENTS`
- `VECTOR_ORIGINALITY_CLAIMS_SAFE_IF_FRAMED_AS_INDEPENDENT_DISTINCTIVE_INTEGRATION`

Preferred public description:

> VECTOR is an independently developed reference architecture that integrates established ideas in provenance, human oversight, deterministic validation, decision tracing, replay, and execution governance into a distinctive end-to-end boundary model.

This named reference does **not** claim:

- world first
- first system
- patentably novel
- no prior art exists
- invented provenance
- invented Replay
- invented HITL
- invented Decision Trace
- “the Decision Trace standard”

Decision Trace naming review remains future work. This product name is **VECTOR Public Reference v0.1**, not “Decision Trace v0.1.”

---

## 7. Relationship to the 2026-08-21 baseline

Historical pre-release public state record:

[`PUBLIC_RELEASE_BASELINE_2026-08-21.md`](PUBLIC_RELEASE_BASELINE_2026-08-21.md)

- The baseline is the historical pre-release public state record.
- This file is the named release identity record.
- The baseline should **not** be silently rewritten.
- The baseline said no product version existed at capture time. That was true then. This successor identity file names the reference.

Source-of-truth order after this named reference exists:

1. Annotated Git tag `v0.1.0` on vector-core
2. This file at that tagged commit
3. Historical [`PUBLIC_RELEASE_BASELINE_2026-08-21.md`](PUBLIC_RELEASE_BASELINE_2026-08-21.md)
4. GitHub Release notes for `VECTOR Public Reference v0.1`
5. README current-release pointer (navigation only)

`main` may move later. The tag must not.

---

## 8. Version semantics

| Token | Meaning |
| --- | --- |
| Product name `VECTOR Public Reference v0.1` | First named public reference baseline of the architecture and public-core ecosystem |
| Git tag `v0.1.0` | Immutable identifier of that named reference in `vector-core` |
| `0.x` | Public reference architecture is evolving; no API stability guarantee |
| `0.1` | First named public reference. Does **not** mean production-ready runtime |
| Patch `v0.1.1` | Documentation corrections / non-behavioral public-reference fixes after `v0.1.0` is public |
| Minor `v0.2.0` | Material public-reference architecture expansion that remains pre-1.0 |
| Major `v1.0.0` | Only after a separately designed readiness policy. **Not** defined here. **Not** tied to Stage 6 |

Internal schema versions (`schema_version`, CAD v1/v2/v3, Ingress v0, Core-0x v0) are **not** this product version.

---

## 9. Known limitations

1. Decision Trace naming review remains future work.
2. No patent search has been performed.
3. No trademark search has been performed.
4. Public VECTOR v0.1 is a reference release, not an operational release.
5. Private CAD / ERA / `vector-project` are not included.
6. Chronicle `signals/**` remains public but Apache-excluded by default.
7. Weaver excluded historical / evidence / third-party / human-witness material remains outside the Apache grant.
8. Stage 6 / Evidence admission / Replay / Weaver execution / Witness PASS remain unauthorized by this release.
9. The annotated tag is unsigned; no signing key was configured for this release.
10. `1.0` readiness criteria are not defined and must not be implied by v0.1.

---

## 10. Tag immutability

After public publication, treat `v0.1.0` as immutable. Do not move, delete, or repoint it for ordinary errors. Ordinary corrections become successor documentation and, if release-significant, `v0.1.1`. Only an extraordinary explicit security/legal Owner decision may consider tag withdrawal or replacement.

---

## 11. What is not included

- GitHub automatic source archives of tagged `vector-core` only; no custom release ZIP
- real handoff ZIPs, real Ingress results, real Replay / Verification operational results
- Witness packages, identities, or signatures
- CAD / ERA / private `vector-project` trees
- Chronicle `signals/**`
- Owner operational authorization artifacts

This named reference does **not** authorize Stage 6, Evidence admission, Replay, Weaver execution, or Independent Witness PASS.
