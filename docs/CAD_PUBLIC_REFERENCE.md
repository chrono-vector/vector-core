# CAD-Vortex (sanitized public reference)

CAD-Vortex is a VECTOR Plane 2 external-observation intake and normalization component.

It sits between unbounded or preserved external material and Chronicle-eligible observation records. V1 implements a frozen, deterministic local UTF-8 text intake slice only.

This note is a sanitized public-reference summary. Private implementation-verification records are **not** included in this public tree and must not be read as public-release certificates. The private CAD satellite repository remains PRIVATE.

## V1 contract

V1 accepts only:

- one existing local UTF-8 text file
- one caller-supplied metadata envelope

and emits one deterministic observation candidate.

It does not:

- establish truth
- perform interpretation-as-fact
- verify claims
- write Chronicle automatically
- activate Runtime Governance
- activate Guard/Gate/executor
- activate External Execution Control Bridge
- provide production readiness

Invariant:

Observation is not interpretation.  
Interpretation is not verification.  
Verification is not execution.

## What `accepted-for-structured-observation` means

Structural CAD-Vortex intake succeeded.

It does not mean Observer-approved, Chronicle-written, validation-admissible, or execution-authorized.

Admissibility posture is always `BRIDGE_INADMISSIBLE`. Observation posture is always `descriptive_only`.

## Runtime

Python standard library only. No network. No directory intake. No URL intake. No ERA inventory input. No persistent runtime store.

Satellite copy in this public tree: `cad/`.

## Additive v2 claimed lineage

V2 is optional caller-supplied ERA claimed-lineage on the existing local-file path.

- Missing `lineage` or JSON `null` remains the frozen v1 path.
- Present well-formed `lineage` emits `cad-vortex-observation-candidate-v2`.
- Present but malformed `lineage` is refused. Malformed fields are not persisted.
- Lineage is caller-supplied claimed metadata. CAD-Vortex does not invent required lineage assertions.
- When lineage is present, the caller must supply `kind` = `era_claimed`. Missing, null, empty, wrong-type, or any other `kind` is refused.
- Claimed lineage is not verified lineage. CAD-Vortex does not read ERA or verify ERA inventory.
- Lineage fields are not identity material. `normalization_version` remains `cad-vortex-normalize-v1`. Candidate IDs remain `cv-oc-v1-`.

## Additive v3 emitted-path schema

V3 is an optional, explicitly pinned candidate schema. It encodes the canonical **emitted** `era_relative_path` grammar already enforced by runtime. It does not replace raw-input canonicalization. Runtime may still convert `\` to `/` before emitted output is considered.

- Frozen v1 and accepted v2 remain unchanged.
- Default lineage emission remains `cad-vortex-observation-candidate-v2`.
- v3 is emitted only when the caller explicitly pins `schema_version` to `cad-vortex-observation-candidate-v3`.
- Missing explicit v3 pin continues to emit accepted v2. There is no automatic v2→v3 migration.
- Identity remains `cv-oc-v1-`. `normalization_version` remains `cad-vortex-normalize-v1`.
- Claimed lineage remains claimed, not verified. CAD-Vortex does not read ERA or verify ERA inventory.
- v3 does not create Chronicle authority, execution authority, or production readiness.

## Rights

The path-independent CAD copy in this Public VECTOR repository is licensed Apache-2.0 **here only**. The private `cad-vortex` satellite repository remains PRIVATE and separately governed. This copy does not relicense that satellite. See `LICENSE_DECISION.md`.
