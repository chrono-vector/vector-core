# Public Release Baseline — 2026-08-21

**Date:** 2026-08-21  
**Status:** `PUBLIC_RELEASE_BASELINE_2026-08-21`  
**Kind:** documentation baseline record for the current public VECTOR ecosystem  
**Not:** a software release, Git tag, GitHub Release, operational authorization, Evidence admission, Replay authorization, Weaver execution, Independent Witness PASS, or Stage 6

This file is the Current Public Baseline for Public VECTOR v0. It records the public ecosystem as verified on 2026-08-21. It does **not** create a new product version.

---

## 1. Purpose

Record a durable, human-readable baseline after these already-closed public waves:

- Public VECTOR v0 publication
- Public Satellite License Alignment
- Public Ecosystem Consistency Check
- Public Project Positioning / Enterprise README Review
- Originality / Prior-Art claim alignment

This baseline preserves architecture, licensing, originality framing, and nonclaims. It does **not** authorize operations.

---

## 2. Public ecosystem repositories

| Surface | Public repository | Branch | Role |
| --- | --- | --- | --- |
| **vector-core** | [chrono-vector/vector-core](https://github.com/chrono-vector/vector-core) | `main` | Primary public VECTOR reference / core |
| **Weaver Forge** | [chrono-vector/weaver-forge](https://github.com/chrono-vector/weaver-forge) | `main` | Public Weaver Forge core and VECTOR read-only package ingress / reference tooling |
| **Runtime Governance Public** | [chrono-vector/vector-runtime-governance](https://github.com/chrono-vector/vector-runtime-governance) | `main` | Public governance / constitutional / reference layer; not an execution engine |
| **Chronicle** | [chrono-vector/vector-signal-chronicle](https://github.com/chrono-vector/vector-signal-chronicle) | `main` | Observation / reference surface with a human promotion boundary |

Visibility at this baseline: all four remotes are the already-public GitHub repositories named above. This record does **not** change visibility.

---

## 3. Exact pinned public commits

Verified on 2026-08-21: each repository was on `main`, `HEAD` matched `origin/main`, ahead/behind was `0 / 0`, and the working tree was clean.

| Surface | Pinned commit |
| --- | --- |
| vector-core | `30c8ac478899a0326f3e6e60725071ef51d19b96` |
| Weaver Forge | `3893c1b035d374c361584f7a63ed646f4aaf2c93` |
| Runtime Governance Public | `8ea196072b4c27a3e756d7f9185ffa156d9be07b` |
| Chronicle | `077e80954a7f44211fd68e778c38b7b868e4bf43` |

The commit that adds this file to vector-core is a documentation successor. It will have a newer vector-core hash. That is expected and is **not** a mismatch with the pin above.

Weaver Forge, Runtime Governance Public, and Chronicle were **not** mutated to stamp this baseline date. Their pins above remain the current public satellite tips.

---

## 4. Public / private roles

### Public

- **vector-core:** sanitized Public VECTOR v0 reference architecture, schemas, validators, templates, synthetic fixtures/tests, and public interfaces.
- **Weaver Forge:** community receipts plus VECTOR Package Ingress v0 as a read-only checking boundary.
- **Runtime Governance Public:** constitutional / orientation documents. It does not execute VECTOR.
- **Chronicle:** public observation / reference surface. Human promotion remains the Chronicle admission gate.

### Private / not in this public baseline

- ERA (`external-research-archive`) remains private.
- CAD (`cad-vortex` satellite repository) remains private. A path-independent CAD copy exists inside vector-core; that copy does **not** publish the private CAD repository.
- private `vector-project` remains private.
- real Evidence, real Replay outputs, real Witness packages, and Owner operational authorization remain separately governed and are not part of this baseline.

Public VECTOR v0 is a reference architecture / public core. It is **not** an operational release.

---

## 5. License scope

Apache-2.0 is a **reuse license**. It does **not** transfer copyright ownership. This baseline does **not** add custom restrictions to Apache-2.0.

### Public Core (Apache-2.0 where applicable)

- architecture
- protocols
- schemas
- validators
- templates
- synthetic fixtures/tests
- public interfaces
- reference implementations
- reusable governance / reference docs

| Surface | License standing at this baseline |
| --- | --- |
| vector-core | Apache-2.0 for this Public VECTOR repository |
| Weaver Forge | `WEAVER_FORGE_PUBLIC_CORE` = Apache-2.0; historical evidence / third-party / human witness / identity / operational authorization remain Apache-excluded / separately governed |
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

Third-party rights remain governed separately where excluded from Apache-2.0. Public visibility is not a license grant.

---

## 6. Architecture summary

Current public reference path:

```text
External Sources
→ ERA                         (private preservation; not included)
→ CAD                         (private satellite; path-independent copy in vector-core)
→ Human Promotion Gate
→ Observation Chronicle
→ Decision Process
→ Decision Trace
→ Verification
→ Replay eligibility / replay authorization
→ Weaver Handoff Control
→ Read-only Weaver Ingress
```

The detailed public map is [`ARCHITECTURE.md`](ARCHITECTURE.md). The component inventory is [`COMPONENT_MAP.md`](COMPONENT_MAP.md).

Important:

- ERA remains private
- CAD remains private
- private `vector-project` remains private
- Public VECTOR v0 is a reference architecture / public core, not an operational release
- no Stage 6 is authorized

---

## 7. Boundary / nonclaim principles

```text
Observation ≠ Interpretation
Interpretation ≠ Verification
Verification ≠ Execution
Schema-valid ≠ True
Replayable ≠ Externally True
Replay eligible ≠ Replay authorized
Ingress Ready ≠ Evidence admitted
Ingress Ready ≠ Weaver execution authorized
External review ≠ constitutional authority
Human/Owner authorization ≠ machine validation
```

See also [`BOUNDARIES_AND_NONCLAIMS.md`](BOUNDARIES_AND_NONCLAIMS.md).

---

## 8. Originality / public positioning

Integrated accepted conclusions:

- `VECTOR_ARCHITECTURE_INDEPENDENTLY_DISTINCT_WITH_KNOWN_PRIOR_ART_COMPONENTS`
- `VECTOR_ORIGINALITY_CLAIMS_SAFE_IF_FRAMED_AS_INDEPENDENT_DISTINCTIVE_INTEGRATION`

Preferred public description:

> VECTOR is an independently developed reference architecture that integrates established ideas in provenance, human oversight, deterministic validation, decision tracing, replay, and execution governance into a distinctive end-to-end boundary model.

This baseline does **not** claim:

- world first
- first system
- patentably novel
- no prior art exists
- VECTOR invented provenance / replay / HITL / Decision Trace
- the Decision Trace standard

---

## 9. Explicit nonclaims

This baseline does **not** assert:

- production readiness, deployment approval, or operational fielding
- Stage 5 overall operational closure
- Stage 6 of any kind
- Evidence admission
- Replay authorization or Replay execution
- Weaver execution authorization
- Independent Witness PASS
- that Ingress Ready is Evidence, Truth, or execution authority
- certification, legal compliance, regulatory approval, guaranteed safety, or truth verification
- that Public VECTOR v0 is an operational release
- that Apache-2.0 transfers copyright ownership
- that all related repositories or artifacts are open source
- publication of CAD, ERA, or private `vector-project`
- relicensing of Chronicle `signals/**` or Weaver historical / evidence / third-party / identity material

---

## 10. Known limitations

These are recorded facts. They are **not** blockers for this documentation baseline:

1. Decision Trace naming review remains future work. The artifact was not renamed and no term-priority claim is made.
2. Chronicle contains historical wording about Runtime Governance execution. Current-reading banners and markers distinguish current architecture from that historical text.
3. No patent search has been performed.
4. No trademark search has been performed.
5. Public VECTOR v0 is a reference, not an operational release.
6. This public baseline does not include private CAD / ERA / `vector-project` content.
7. This public baseline does not authorize Stage 6, Evidence admission, Replay, Weaver execution, or Witness PASS.
8. Third-party rights remain governed separately where excluded from Apache-2.0.

---

## 11. Historical closure chain

Already-closed public milestones captured by this baseline:

### Public VECTOR v0 publication

Status: `PUBLIC_VECTOR_V0_PUBLISHED_VERIFIED_AND_CLOSED`

Initial public vector-core commit: `6e8fe3a229520f0261c69d2c0c2c0f5cf12fa5ec`

### Public Satellite License Alignment

Status: `PUBLIC_SATELLITE_LICENSE_ALIGNMENT_APPLIED_PUSHED_VERIFIED_AND_CLOSED`

Resulting tips at that closure:

- Weaver Forge `7367645ec83556426d6351c23eb8c51e6038719d`
- Runtime Governance Public `767463f346a93f8a5798ca5d36fae7c7a603dbb2`
- Chronicle `c66c98d0ad9366faaf11bb75421deb98a4c22ae9`

### Public Ecosystem Consistency Check

Status: `PUBLIC_ECOSYSTEM_CONSISTENCY_CHECK_REMEDIATED_PUSHED_VERIFIED_AND_CLOSED`

Resulting tips:

- vector-core `e455aadb74153063285bbda77bf562512e12fe5b`
- Weaver Forge `e2cc59c7c882e90a79dff58b35d2ca37be81c199`
- Runtime Governance Public `d5bc4db4c7142bc734b9285a3afdc879c8e433b8`
- Chronicle `126398fa2314e15537231ef8d95c06c6e936f2d6`

### Public Project Positioning / Enterprise README Review

Status: `PUBLIC_PROJECT_POSITIONING_ENTERPRISE_README_REVIEW_REMEDIATED_PUSHED_VERIFIED_AND_CLOSED`

Public tips recorded by that closure, and re-verified as the starting tips for this baseline:

- vector-core `30c8ac478899a0326f3e6e60725071ef51d19b96`
- Weaver Forge `3893c1b035d374c361584f7a63ed646f4aaf2c93`
- Runtime Governance Public `8ea196072b4c27a3e756d7f9185ffa156d9be07b`
- Chronicle `077e80954a7f44211fd68e778c38b7b868e4bf43`

---

## 12. Verification / clean-state evidence

Pre-record verification on 2026-08-21:

| Check | Result |
| --- | --- |
| Expected public tips | matched on all four repositories |
| `HEAD == origin/main` | true on all four |
| Ahead / behind | `0 / 0` on all four |
| Working trees | clean on all four |
| Remote `refs/heads/main` | matched the local pins on all four |
| Visibility | existing public GitHub remotes unchanged |
| Apache `LICENSE` text | not modified |
| Absolute local Owner paths in this record | none |
| Private artifact paths / secrets / witness identities / real Evidence | none included |
| Tests | not run; this is a docs-only record |

This file's in-repo links:

- [`README.md`](README.md)
- [`ARCHITECTURE.md`](ARCHITECTURE.md)
- [`BOUNDARIES_AND_NONCLAIMS.md`](BOUNDARIES_AND_NONCLAIMS.md)
- [`COMPONENT_MAP.md`](COMPONENT_MAP.md)
- [`LICENSE`](LICENSE)
- [`LICENSE_DECISION.md`](LICENSE_DECISION.md)

---

## 13. Future work

This list is **not** authorization to start the work:

- Public Release v0.1 / tagging policy decision (policy/design first; not immediate tagging)
- Enterprise commercialization boundary design
- Trademark / project name review
- Decision Trace naming review
- Professional patent search
- Chronicle third-party content hygiene
- no further public work for now

Do **not** read this list as starting:

- Stage 6
- Replay
- Evidence admission
- Weaver execution
- patent filing
- trademark filing
- commercial outreach

---

## 14. No Stage 6

Stage 6 is **not** authorized.

This baseline does **not** admit Evidence, authorize Replay, authorize Weaver execution, issue Independent Witness PASS, or treat Ingress Ready as Truth.

The public path stops at human / Repository Owner review of a read-only Ingress result. Evidence / Truth / Weaver Execution / Stage 6 are **not** on that path.

---

## 15. How to read this file

Use this file as the dated public snapshot of Public VECTOR v0 after the 2026-08-21 publication, license-alignment, consistency, and positioning waves.

Do **not** use it as:

- a Git tag
- a GitHub Release
- an operational runbook
- a commercialization announcement
- a substitute for [`LICENSE`](LICENSE)
