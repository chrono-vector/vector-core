# Chronicle public interface

The Observation Chronicle is a **separate** public repository for curated observation records.

This public tree does **not** copy Chronicle `signals/`, observer-review bodies, or third-party social-media titles/URLs/text.

## What a third party should use Chronicle for

- Understand that VECTOR treats Chronicle as an **observation** surface, not an execution surface.
- Treat human promotion as the admission gate from CAD / staging into Chronicle.
- Treat later IG-03 references as **human-selected locators**, not as truth or as automatic intake.

## What this public tree includes instead

- IG-03 validator (`validators/ig03/`) which accepts an in-memory mapping and does not read Chronicle files.
- Decision-input reference schema (`schemas/chronicle_decision_input_reference_v0.schema.json`).
- Synthetic Decision Trace examples that use `synthetic://` locators, not live signal paths.

## What must not be inferred

- This public tree does **not** republish the Chronicle raw archive.
- Public visibility of `vector-signal-chronicle` does **not** by itself settle third-party republication rights for `signals/` content. That remains an Owner rights item (see the R4 report).
- Historical Chronicle architecture notes that describe a two-repo “Runtime Governance executes” loop are **constitutional-historical**, not the current IG/Core/Weaver Ingress path.

## Observer principles retained (without copying operational files)

- Observe before interpret.
- Human judgment remains authoritative.
- External narratives are recorded as observations, not as verified truth.
- Observation never directly authorizes execution.
