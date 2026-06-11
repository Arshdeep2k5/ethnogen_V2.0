# src/ethnogen_nexus/core/molecule_object.py
from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from rdkit import Chem

@dataclass
class MoleculeObject:
    """
    MoleculeObject dataclass enforcing NFR-2.
    Tracks smiles, safety_flags, qed, conformer_3d, and admet_safety_profiles.
    """
    smiles: str
    safety_flags: Dict[str, int] = field(default_factory=dict)
    qed: float = 0.0
    conformer_3d: Optional[Chem.Mol] = None
    admet_safety_profiles: Dict[str, Any] = field(default_factory=dict)
    molecule_id: Optional[str] = None
