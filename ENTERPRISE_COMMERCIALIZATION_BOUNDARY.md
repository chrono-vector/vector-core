# VECTOR Enterprise Commercialization Boundary

**Document type:** boundary / positioning document.  
**Not a governance authority.** This file describes the Public Core / separately governed / potential enterprise-value split for VECTOR. It does **not** itself authorize implementation, execution, Evidence admission, Replay, Weaver execution, Stage 6, certification, pricing, contractual offers, or commercial launch.

**Current Public Reference:** VECTOR Public Reference v0.1.1.  
**License of this Public Core repository:** Apache License 2.0 (`LICENSE`). This file does not modify `LICENSE`, `NOTICE`, or any `LICENSE_SCOPE.md`.

Working commercial labels used below (Public Core; Enterprise Boundary Integration; Managed Verification Operations; Advisory and Supported Operations) are **design labels only**. They are not approved trademarks, product launches, pricing, or contractual offers.

---

## 1. Purpose and Status

This document records the Enterprise Commercialization Boundary for VECTOR Public Core and related separately governed surfaces.

Its purpose is to state, in one place:

- what remains free Public Core under Apache-2.0 where identified;
- what remains private or separately governed, and therefore **outside the Apache-2.0 grant**;
- where paid enterprise value **may** exist without relicensing or restricting Public Core;
- what a managed service **may** and **must not** become;
- advisory / support and customer-specific extension boundaries;
- the license / rights boundary and the authority / nonclaim boundary.

This file is descriptive and governance-first. It is **not**:

- an implementation authorization;
- an execution authorization;
- Evidence admission;
- Replay authorization;
- Weaver execution authorization;
- Stage 6;
- a certification;
- a commercial launch.

Publication of this file is **not** implementation. Checking described here is **not** certification.

---

## 2. Public Core

The Public Core remains **free**. Identified Public Core material in this repository is licensed Apache-2.0. That grant is a reuse license. It does **not** transfer copyright ownership. It does **not** tax, restrict, or relicense Public Core after any later enterprise adoption.

Public Core includes, where identified in this published tree:

- public architecture and nonclaim documents;
- public schemas / protocols / interface contracts;
- deterministic validators and reference implementations;
- synthetic fixtures and safe demos;
- public interfaces and handoff protocols;
- reusable governance / reference documentation.

Keeping these assets public is the intended adoption path. Paid value must **not** be created by restricting Apache-2.0 Public Core, adding custom downstream restrictions to that grant, or treating Public Core source as becoming restricted after enterprise use.

Do **not** read Apache-2.0 Public Core as a paid-core tax.

---

## 3. Private / Separately Governed Operational Material

The following classes remain private or separately governed where identified. They are **outside the Apache-2.0 grant** of this Public Core. This document does **not** claim that every class already exists as a live store or service in this repository.

Classes include:

- real Evidence;
- real Replay outputs;
- real Witness packages;
- Witness identity / signatures;
- Owner operational authorization;
- private runtime controls;
- private operational stores;
- private customer controls / connectors;
- separately governed Chronicle signal material (`signals/**` by default);
- separately governed Weaver evidence / history / third-party quoted material;
- the separate `cad-vortex` satellite repository;
- ERA preservation-archive materials;
- private engineering workspace operational artifacts.

The Apache-2.0 Public Core license does not license private operational, Evidence, Replay, Witness, identity/signature, customer-specific, or separately governed materials.

Do not infer rights for files outside the published `vector-core` tree.

---

## 4. Paid Enterprise Integration

Potential paid value, if later separately authorized as a commercial offering, may include:

- customer-system mapping to VECTOR boundaries;
- private connectors;
- customer policy mapping;
- IAM binding to human approval gates;
- internal approval-flow integration;
- customer-specific adapters;
- onboarding / integration testing.

Paid integration does **not** replace Owner / human authorization gates.

Customer integration is **not** canonical VECTOR authority. Compatibility is **not** authorization.

This section does **not** launch a product, set pricing, or promise availability.

---

## 5. Managed Service Boundary

Permissible **future** service concepts, if later separately authorized, may include:

- hosted deterministic structural checks;
- hosted read-only package ingress checking;
- managed custody of customer-owned packages / Evidence;
- Replay **preparation** (not Replay authorization);
- dashboards of checking / status results;
- pin / update operations.

A managed service **must not** itself become:

- truth certification;
- Evidence admission authority;
- Replay authorization;
- Weaver execution authorization;
- Stage 6 authorization;
- regulatory certification.

Managed checking is **not** certification. Hosted ingress checking, if ever offered, remains a deterministic checking disposition only. `INGRESS_READY` is not Evidence admitted and is not Weaver execution authorized.

This section does **not** claim that such hosted services currently exist.

---

## 6. Advisory / Support Boundary

Potential paid service categories, if later separately authorized, may include:

- architecture review;
- boundary mapping;
- internal-control design;
- deployment architecture;
- support / SLA as a **future commercial service category**;
- private fixes;
- customer-specific non-canonical extensions.

This file does **not** promise actual SLA terms, support availability, or commercial engagement.

AI review is **not** Repository Owner authority. External or advisory review is **not** constitutional authority.

---

## 7. Customer-Specific Extensions

Customer-specific extensions may remain private and may be non-canonical.

They must **not**:

- weaken VECTOR nonclaims;
- automatically become canonical VECTOR;
- relicense separately governed materials;
- replace human / Owner authority gates.

Customer-specific material remains **outside the Apache-2.0 grant** unless it is separately licensed by the applicable rights holder.

---

## 8. Apache-2.0 and Rights Boundary

Apache-2.0 applies **only** to identified Public Core material.

Excluded material is outside the Apache-2.0 grant.

Public visibility is not a license grant.

The Apache-2.0 Public Core license does not license private operational, Evidence, Replay, Witness, identity/signature, customer-specific, or separately governed materials.

Do **not** describe excluded material as “Apache-2.0 plus extra restrictions,” “Apache-2.0 subject to extra restrictions,” or any equivalent. Excluded material is simply **outside the Apache-2.0 grant**. This document does **not** create any custom downstream restriction on Apache-2.0 Public Core. The grant remains the Apache License 2.0 text in `LICENSE`.

### Chronicle `signals/**`

Chronicle framework / reference material may be Apache-licensed where identified.

`signals/**` may be publicly visible while remaining outside the Apache-2.0 grant by default unless separately licensed.

Public visibility is not reuse permission. No silent relicensing of signal content is implied. Public visibility is not a license grant.

### CAD copy / satellite

The CAD copy under `vector-core/cad/` is part of the published `vector-core` tree and follows the licensing of that published tree.

The `vector-core/cad/` copy does not license the separate `cad-vortex` satellite repository.

The separate `cad-vortex` repository is not converted into Public Core by that copy. Rights are not inferred for files outside the published `vector-core` tree.

This file does not edit `LICENSE`, `NOTICE`, or any `LICENSE_SCOPE.md`.

---

## 9. Authority and Nonclaim Boundary

The following distinctions must not collapse:

```text
schema-valid != true
replayable != externally true
replay eligible != replay authorized
ingress ready != Evidence admitted
ingress ready != Weaver execution authorized
AI review != Repository Owner authority
Observation != Interpretation != Verification != Authorization != Execution
```

Also:

- publication != implementation
- checking != certification
- compatibility != authorization
- customer integration != canonical authority

Related existing public nonclaims remain in force, including:

```text
Observation ≠ Interpretation
Interpretation ≠ Verification
Verification ≠ Execution
Schema-valid ≠ True
Replayable ≠ Externally True
REPLAY_ELIGIBLE_BY_CONTRACT ≠ Replay Authorized
Ingress Ready ≠ Evidence Admitted
Ingress Ready ≠ Weaver Execution Authorized
Ingress Ready ≠ Stage 6
Human/Owner authorization ≠ machine validation
```

`INGRESS_READY` is a deterministic checking disposition only. It is not Evidence admission, truth confirmation, Replay authorization, Weaver execution authorization, or Stage 6.

No machine-generated status replaces the Repository Owner's explicit authority at the defined human gates.

---

## 10. Current Maturity / Future-Candidate Notice

Current bounded public standing:

- Public Release workstream: CLOSED.
- Current Public Reference: VECTOR Public Reference v0.1.1.
- `v0.1.0` is immutable and must not be moved or rewritten by this document.
- Public Core remains Apache-2.0 where identified.
- Stage 6 is not authorized.
- New Evidence admission is not authorized.
- New Replay is not authorized.
- Weaver execution is not authorized.

Paid integration, managed service, advisory / support, and customer-specific commercial offerings described above are **future candidates**. They are not launched products and are not authorized by this file.

This document does not claim regulatory approval, truth certification, world-first status, patentability, or trademark rights.

---

## 11. Explicit Exclusions

This file does **not**:

- launch products;
- set pricing;
- promise an SLA;
- certify compliance;
- claim regulatory approval;
- claim truth certification;
- claim world-first status;
- claim patentability;
- authorize execution;
- create Stage 6;
- admit Evidence;
- authorize Replay;
- authorize Weaver execution;
- reinterpret `INGRESS_READY` as authority;
- relicense separately governed materials;
- restrict Apache-2.0 Public Core;
- convert `cad-vortex`, ERA, Chronicle `signals/**`, or private operational artifacts into Public Core.

Do not expect this Public Core tree to contain real Evidence, real Replay outputs, real Witness packages, Owner operational authorization artifacts, real handoff ZIP bytes, or live customer stores.

---

## 12. Status Statement

This is a boundary / positioning document only.

It does not itself authorize implementation, execution, Evidence admission, Replay, Weaver execution, Stage 6, certification, or commercial launch.

Excluded material is outside the Apache-2.0 grant. Public visibility is not a license grant.
