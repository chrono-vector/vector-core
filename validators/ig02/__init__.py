"""IG-02-B pure CAD Observation Candidate compatibility validator.

This package evaluates one in-memory CAD Observation Candidate mapping
against accepted IG-02-A exclusion / fail-closed rules.

It does not establish Chronicle eligibility, forwarding permission,
Observer approval, persistence, verification, or execution authority.
It does not read Chronicle Markdown, ERA, or CAD source files.
"""

from ig02.compatibility_validate import (
    CompatibilityValidationResult,
    validate_cad_observation_candidate,
)

__all__ = [
    "CompatibilityValidationResult",
    "validate_cad_observation_candidate",
]
