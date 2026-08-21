# VECTOR Public Reference Architecture

**Document type:** derived public reference summary.  
**Not a governance authority.** This file describes the 2026-08-20 standard path as a sanitized public reference. It does not authorize replay, Weaver execution, Chronicle mutation, Evidence admission, production operations, or Stage 6.

**Source of derivation:** accepted dated baselines in the private engineering workspace (`VECTOR_CURRENT_BASELINE_2026-08-20`, `VECTOR_SYSTEM_MAP_BASELINE_2026-08-20`), plus already-public orientation on Runtime Governance Public and Weaver Forge Ingress. Host paths, real package IDs, real Replay IDs, real Ingress result IDs, and Owner operational identifiers are omitted.

**Public VECTOR v0 Reference Candidate — Owner-authorized initial publication.** This map does **not** authorize operations and does **not** treat Stage 6 as already released.

## Standard path

```text
External Sources
    ↓
ERA                                         (private preservation; not in this candidate)
    ↓
IG-01                                       (pinned local inventory-row binding; not ERA authenticity)
    ↓
CAD                                         (structured observation candidate; does not write Chronicle)
    ↓
IG-02                                       (compatibility / non-admitted staging)
    ↓
Human Promotion Gate                        (PROMOTE / HOLD / REJECT)
    ↓
Observation Chronicle                       (human-promoted observation record)
    ↓
IG-03                                       (human-selected decision-input reference)
    ↓
Core-01 Decision Process                    (bounded proposal; human_final_decision_required)
    ↓
IG-04 Decision Trace                        (process record; not execution)
    ↓
IG-05-A Structural Verification             (schema-valid ≠ true)
    ↓
Core-02 Verification Result Registry        (referable structural result; not truth)
    ↓
Core-03 Replay Contract                     (eligibility only)
    ↓
IG-05-C Replay Eligibility / Bounded Gate
    ↓
Core-04 Weaver Handoff Control              (request/package control; not Weaver invocation)
    ↓
Repository Owner Handoff Authorization
    ↓
VECTOR Handoff Package v0                   (not included as real bytes)
    ↓
Weaver Forge — VECTOR Package Ingress v0    (public read-only ZIP checking boundary)
    ↓
Deterministic Weaver Ingress Result
    ↓
Human / Repository Owner Review
    ↓
STOP
Evidence / Truth / Weaver Execution / Stage 6
are NOT on this path
```

## Optional replay path (not on the Weaver-ingress path)

```text
Core-03 Replay Contract
    ↓
IG-05-C Replay Eligibility
    ↓
[separate Owner authorization]
    ↓
Core-05 Bounded Replay Executor             (implementation omitted from this v0 candidate)
    ↓
Replay Result
```

`REPLAY_ELIGIBLE_BY_CONTRACT ≠ Replay Authorized`

Closed historical replay demonstrations, if any, are **not** restated here as public-release certificates and are **not** included as operational bytes.

## Optional independent external review

Source Weaver GPT (or any external reviewer) sits **off the standard path**. It is not a required stage between a VECTOR package and Weaver Forge Ingress.

`External review ≠ constitutional authority`

## Readout surface

IG-07 Human Explanation is a readout attached to recorded artifacts. It does not add authority.

## Human gates that remain

| Gate | Role |
| --- | --- |
| Chronicle promotion | Sole Chronicle-admission gate |
| Replay execution | Separate Owner authorization; eligibility is not authorization |
| Weaver handoff | Owner may authorize package delivery |
| Ingress-result review | Deterministic result still requires human review |
| Evidence admission | Not reached by this architecture |
| Weaver execution | Not authorized by Ingress |
| Stage 6 | Not entered |

`No machine-generated status replaces the Repository Owner's explicit authority at the defined human gates.`

`Human/Owner authorization ≠ machine validation`

## Sidecars (not authority)

Included as optional public-safe contracts only:

- Core Pipeline Preflight
- Portability v0
- Registry versioning / migration plan

Omitted from this public tree because they still carry private operational defaults or operational bytes:

- Operational Health reporting implementation (Owner-machine path defaults)
- Local registry backup snapshots
- Core-05 replay executor implementation
- ERA provenance index implementation

## Layer roles

| Layer | Does | Does not |
| --- | --- | --- |
| ERA | Preserve untrusted external material | Certify truth; admit to Chronicle; belong in a public clone |
| IG-01 | Bind a pinned local inventory row to CAD claimed lineage | Live ERA Git verification as intake authority |
| CAD | Emit a structured observation candidate | Write Chronicle; verify ERA |
| IG-02 | Compatibility / local non-admitted staging | Chronicle admission |
| Human gate | PROMOTE / HOLD / REJECT | Skippable by machine path |
| Chronicle | Record human-promoted observation | Execute; verify downstream truth |
| IG-03 | Human-selected decision-input reference | Auto-select candidates |
| Core-01 | Deterministic bounded proposal | Certify truth; execute |
| IG-04 | Decision Trace | Execution authority |
| IG-05-A / Core-02 | Structural verification and local reference | Truth verification |
| Core-03 / IG-05-C | Replay contract and eligibility | Replay execution |
| Core-04 | Handoff request / package control | Evidence admission; Weaver invocation |
| Weaver Ingress | Read-only ZIP safety / binding / deterministic result | Evidence, Truth, Weaver execution, Stage 6 |

## Explicit STOP

```text
STOP BEFORE:
  Evidence admission
  Truth verification
  Independent Witness PASS
  Downstream Weaver execution
  Stage 6
```

This map does **not** show an automatic ERA → Chronicle writer, a fully automated live pipeline, or Stage 6 as already released.
