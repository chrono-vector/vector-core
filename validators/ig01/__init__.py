"""IG-01-A pure in-memory ERA→CAD claimed-lineage correspondence boundary.

This package compares caller-supplied ERA inventory-record identity/hash,
caller-supplied source bytes, caller-supplied CAD raw hash, and caller-supplied
CAD era_claimed lineage. It does not read ERA, import CAD, verify provenance,
or admit a bridge.
"""

from ig01.era_cad_claimed_lineage_verify import (
    ERACADClaimedLineageVerificationError,
    validate_verification_result,
    verify_claimed_lineage_correspondence,
)

__all__ = [
    "ERACADClaimedLineageVerificationError",
    "validate_verification_result",
    "verify_claimed_lineage_correspondence",
]
