# License decision record

**Status:** `OWNER_SELECTED_APACHE_2_0`  
**Decision date:** 2026-08-21  
**Applies to:** this fresh Public VECTOR repository only (`chrono-vector/vector-core`)

The Repository Owner selected **Apache License 2.0** for Public VECTOR v0 on 2026-08-21.

This file is a historical/publication decision record. It is not a substitute for [`LICENSE`](LICENSE). The grant is the Apache License 2.0 text in `LICENSE`.

## Scope of this decision

- This decision licenses the sanitized Public VECTOR v0 reference tree in this repository under Apache-2.0.
- It does **not** automatically relicense Weaver Forge, Runtime Governance, Chronicle, CAD, ERA, or private `vector-project`.
- Copied/redistributed material in this tree is included only where the Owner has licensing authority and the material is compatible with Apache-2.0.
- Satellite repositories remain separately governed by their own license files. This repository's Apache-2.0 grant does not automatically relicense them.

## What remained separately governed at this publication

| Surface | Standing after this publication |
| --- | --- |
| private `vector-project` | remains PRIVATE; not relicensed by this repository |
| `cad-vortex` satellite repository | remains PRIVATE; the path-independent copy in this tree is licensed here only |
| `weaver-forge` | separately governed; SPDX alignment was deferred at this publication |
| `vector-runtime-governance` | separately governed; SPDX alignment was deferred at this publication |
| `vector-signal-chronicle` | separately governed; `signals/` is not included here |
| ERA (`external-research-archive`) | remains PRIVATE; dumps are not included |

## Later satellite standing (2026-08-21)

A separately authorized satellite license-alignment wave later recorded:

| Surface | Current public license standing |
| --- | --- |
| `weaver-forge` | Apache-2.0 for `WEAVER_FORGE_PUBLIC_CORE`; historical evidence / third-party / human witness / identity / operational authorization excluded (`LICENSE_SCOPE.md`) |
| `vector-runtime-governance` | Apache-2.0 for Owner-authored documents in that repository |
| `vector-signal-chronicle` | Apache-2.0 for Owner-authored framework/reference material; `signals/**` remains public but excluded from Apache-2.0 by default |
| `cad-vortex` satellite | remains PRIVATE |
| ERA | remains PRIVATE |
| private `vector-project` | remains PRIVATE |

This repository still does **not** relicense those surfaces. Read each repository's own `LICENSE` / `LICENSE_SCOPE.md` / `NOTICE`.

## Reuse, copyright, and separately governed work

Apache-2.0 on this Public Core is a reuse license. It does **not** transfer copyright ownership.

Public Core being Apache-2.0 does **not** prevent separately governed paid implementation, enterprise integration, managed hosting, compliance-oriented services, custom policy/verification tooling, private operational extensions, SLA/support, or enterprise contracts.

That grant still does **not** license real Evidence, real Replay outputs, real Witness packages, Owner operational authorization, CAD, ERA, private `vector-project`, Chronicle `signals/**`, or Weaver historical/evidence/third-party/human-identity material.

Do not read this file as adding custom restrictions to Apache-2.0. The grant remains the Apache License 2.0 text in `LICENSE`.

## Classification used in `PUBLIC_EXPORT_MANIFEST.json`

| Class | Meaning in this published tree |
| --- | --- |
| `OWNER_LICENSED_APACHE_2_0` | Owner-authored/controlled material previously lacking SPDX, now licensed Apache-2.0 **in this Public VECTOR repository only** |
| `OWNER_ORIGINAL_CLEAR` | New public glue written for the Public VECTOR tree and licensed Apache-2.0 with this repository |
| `EXISTING_PUBLIC_REPO_CLEAR` | Owner-authored material already on a public Owner repo; copied here under Owner authority. The source repository itself is **not** declared Apache-2.0 by this copy |
| `THIRD_PARTY_LICENSE_CLEAR_WITH_NOTICE` | Not used for vendored files (none vendored). `jsonschema` is a dependency only; see `NOTICE` |
| `THIRD_PARTY_LICENSE_REQUIRES_ACTION` | Not present |
| `RIGHTS_UNCLEAR_DO_NOT_EXPORT` | Excluded |
| `PRIVATE_OPERATIONAL_DO_NOT_EXPORT` | Excluded |

## Historical note

The 2026-08-21 candidate package recorded `LICENSE_DECISION_REQUIRED` and compared Apache-2.0, MIT, dual documentation licensing, and all-rights-reserved. Independent review concluded the candidate was ready pending Owner license/publication decision. The Owner then selected Apache-2.0 for this fresh Public VECTOR repository.
