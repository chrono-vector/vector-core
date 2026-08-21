# Component map (public reference)

Logical names only. No local absolute Owner paths.

| Component | Candidate location | Public role | Not |
| --- | --- | --- | --- |
| Architecture glue | `ARCHITECTURE.md`, this file, `README.md` | Describe the current path | Authority; release certificate |
| Boundary model | `BOUNDARIES_AND_NONCLAIMS.md` | Prevent collapse of planes | License grant |
| Core JSON schemas | `schemas/` | Interface contracts | Truth; operational records |
| IG-01 | `validators/ig01/` | ERA inventory-row ↔ CAD claimed-lineage structural binding | ERA authenticity; dump republication |
| IG-02 | `validators/ig02/` | Compatibility check; non-admitted staging transform/writer | Chronicle write |
| IG-03 | `validators/ig03/` | Human-selected Chronicle decision-input reference | Auto-selection; filesystem Chronicle read |
| IG-04 | `validators/ig04/` | Decision Trace production / Chronicle-reference binding | Execution |
| IG-05 | `validators/ig05/` | Structural verification, result binding, replay eligibility | Truth; replay authorization |
| IG-06 | `validators/ig06/` | Pre-handoff envelope | Weaver invocation |
| IG-07 | `validators/ig07/` | Human explanation / readout | Added authority |
| Core-01 | `validators/decision_process/` | Bounded decision proposal | Execution authority |
| Decision Trace fixtures | `validators/decision_trace/` | Synthetic constructors only | Live emitter |
| Core-02 | `validators/verification_registry/` | Local structural result registry | Evidence admission |
| Core-03 | `validators/replay_contract/` | Replay contract | Replay execution |
| Core-04 | `validators/weaver_handoff/` | Handoff request control | Handoff authorization; Weaver run |
| Portability / versioning / preflight | `validators/portability/`, `validators/registry_versioning/`, `validators/core_pipeline_preflight/` | Sidecar contracts | Production SLO; restore authority |
| CAD-Vortex | `cad/` | Plane-2 local UTF-8 intake / normalization | ERA reader; Chronicle writer |
| CAD schemas | `cad/schemas/` | Observation-candidate contracts v1–v3 | Verified lineage |
| Synthetic examples | `examples/` | Explicit synthetic placeholders | Real packages / signals |
| Weaver Ingress schema | `integrations/weaver/` | Result-schema copy + pointer | Ingress implementation; Witness |
| Chronicle interface note | `docs/CHRONICLE_PUBLIC_INTERFACE.md` | How to treat the public Chronicle | Raw archive publication |
| ERA preservation note | `docs/ERA_PRIVATE_PRESERVATION.md` | Keep ERA private | Redistribution authority |
| License | `LICENSE`, `LICENSE_DECISION.md`, `NOTICE` | Apache-2.0 for this Public VECTOR repository | Relicense of private/satellite source repos |

## External public components (not copied wholesale)

| Logical repository | Visibility at preparation | Candidate treatment |
| --- | --- | --- |
| `weaver-forge` | PUBLIC | Link / document Ingress; copy result schema only |
| `vector-runtime-governance` | PUBLIC | Constitutional / orientation surface; not duplicated as the running path |
| `vector-signal-chronicle` | PUBLIC | Observation repository; `signals/` not copied |

## External private / local components (not exported)

| Logical repository | Visibility at preparation | Candidate treatment |
| --- | --- | --- |
| `vector-project` | PRIVATE | Source of sanitized validators/schemas only; history not exported |
| `cad-vortex` | PRIVATE | Path-independent satellite copy; verification records not exported |
| `external-research-archive` | local-only | Excluded |
