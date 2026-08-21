# Weaver public ingress boundary (pointer)

Weaver Forge is the already-public host of **VECTOR Package Ingress v0**, a read-only ZIP checking boundary.

This repository **does not** duplicate the Weaver repository and does **not** relicense it.

## Included here

- `weaver_vector_ingress_result_v0.json` — public result-schema copy for cross-reference
- this pointer

## Not included here

- Weaver Ingress Python implementation and public unittest (remain in `weaver-forge`)
- Weaver community receipts, RC8 packages, Grok Build verification trees
- real VECTOR handoff ZIPs
- real Ingress result JSON
- Witness identities or signatures

## Conceptual public location

- Logical repository: `weaver-forge`
- Path: `external_verifications/vector-handoff/`
- Implementation: `external_verifications/vector-handoff/vector-ingress-v0/`

Public default: run the in-repo synthetic unittest. A real ZIP path is optional Owner-local integration only and is **not** required to understand this public reference.

The copied result schema remains Owner-authored material from already-public `weaver-forge`. Redistribution of that copy in this Public VECTOR tree is under Apache-2.0 as Owner-controlled material here. The `weaver-forge` repository remains a separate public surface. Its Owner-controlled Public Core is Apache-2.0 with documented exclusions; this pointer does not relicense excluded Weaver material.

## Nonclaims

```text
VECTOR Ingress ≠ Independent Witness
VECTOR Ingress ≠ Evidence admission
VECTOR Ingress ≠ Truth verification
VECTOR Ingress ≠ Replay authorization
VECTOR Ingress ≠ Stage 6
INGRESS_READY ≠ Evidence Admitted
INGRESS_READY ≠ Truth Verified
INGRESS_READY ≠ Replay Authorized
INGRESS_READY ≠ Weaver Execution Authorized
INGRESS_READY ≠ Stage 6 Authorized
INGRESS_READY ≠ Independent Witness PASS
```

v0 public input is a ZIP path only. The evaluator returns a data object. It does not write into the package, Weaver, VECTOR, Chronicle, or witness-submissions.
