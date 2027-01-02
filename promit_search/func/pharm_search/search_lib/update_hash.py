
"""Takes in a list of rdkit molecules, and for new ones, adds them to
molecule hashmap.
"""

from loguru import logger
from pathlib import Path

import warnings
with warnings.catch_warnings(record=True):
    from rdkit import Chem
    from rdkit.Chem import SDMolSupplier

from .mcs_rmsd import mcs_rmsd

def update_hash(mole_hash: dict[str, Chem.Mol], moles: SDMolSupplier, initial_molecule: Chem.Mol,
    rmsd_cutoff: float) -> dict[str, Chem.Mol]:
    """Takes in the mole name --> RDKit hash and the newest batch of 
    SDFs. Finds the RMSD for them, and then adds to the hash if not already present

    Args:
        mole_hash: hashmap. Takes molecule name and returns its RDKit molecule
        moles: the molecules to be added
        initial_molecule: the initial molecule. How RMSD is found.
        rmsd_cutoff: the maximum RMSD to be allowed in.

    Returns:
        the hashmap with new values added in
    """
    # for each molecule
    new: int = 0
    for mol in moles:
        # get name and see if present
        name: str = mol.GetProp("_Name").strip()
        if name in mole_hash:
            continue
        # calculate RMSD
        (rmsd, mcs) = mcs_rmsd(mol, initial_molecule)
        if rmsd < 0 or rmsd > rmsd_cutoff:
            continue
        # update mol
        mol.SetDoubleProp("rmsd", rmsd)
        mole_hash[name] = mol
        new = new + 1
        if new % 250 == 0:
            logger.info("Total of {} new molecules added".format(new))
    # return
    logger.info("Found {} new molecules. Total is now {}".format(new, len(mole_hash)))
    return mole_hash