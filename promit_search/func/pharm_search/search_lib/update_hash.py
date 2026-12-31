from rdkit.Chem import SDMolSupplier

from loguru import logger
from pathlib import Path

import warnings
with warnings.catch_warnings(record=True):
    from rdkit import Chem

from .mcs_rmsd import mcs_rmsd

def update_hash(mole_rmsd_hash: dict[str, Chem.Mol], moles: SDMolSupplier, initial_molecule: Chem.Mol) -> dict[str, Chem.Mol]:
    """Takes in the mole name --> RMSD hash and the newest batch of 
    SDFs. Finds the RMSD for them, and then adds to the hash if not already present

    Args:
        mole_rmsd_hash: hashmap. Takes molecule name and returns its RMSD
        pharm_sdf_op: list of all the molecules to be added

    Returns:
        the hashmap with new values added in
    """
    # for each molecule
    new: int = 0
    for mol in moles:
        # get name and see if present
        name: str = mol.GetProp("_Name").strip()
        if name in mole_rmsd_hash:
            continue
        # calculate RMSD
        (rmsd, mcs) = mcs_rmsd(mol, initial_molecule)
        if rmsd < 0:
            continue
        # update mol
        mol.SetDoubleProp("rmsd", rmsd)
        mole_rmsd_hash[name] = mol
        new = new + 1
    # return
    logger.info("Found {} new molecules. Total is now {}".format(new, len(mole_rmsd_hash)))
    return mole_rmsd_hash