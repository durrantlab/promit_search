
"""Calculates maximum common substructure RMSD for 2 molecules 
"""

from rdkit import Chem
from rdkit.Chem import rdFMCS, rdMolAlign


def mcs_rmsd(ref_mol: Chem.Mol, prb_mol: Chem.Mol) -> tuple[float, rdFMCS.MCSResult]:
    """Calculates the maximum common substructure RMSD for 2 molecules.

    Args:
        ref_mol: first molecule
        prb_mol: second molecule

    Returns:
        The mcs RMSD for the 2 molecules
        mcs object
    """
    # prepare molecules
    ref = Chem.RemoveHs(ref_mol)
    prb = Chem.RemoveHs(prb_mol)
    # find maximum common substructures
    mcs = rdFMCS.FindMCS(
        [ref, prb],
        ringMatchesRingOnly=True,
        completeRingsOnly=True,
    )
    # if failed, return nothing
    if mcs.canceled or mcs.numAtoms == 0:
        return -1, mcs
    # get shared substructures
    patt = Chem.MolFromSmarts(mcs.smartsString)
    ref_matches = ref.GetSubstructMatches(patt, uniquify=False)
    prb_matches = prb.GetSubstructMatches(patt, uniquify=False)
    # if failed to find shared
    if not ref_matches or not prb_matches:
        return -1, mcs
    # find RMSD
    maps = [list(zip(pm, rm)) for rm in ref_matches for pm in prb_matches]
    rmsd = rdMolAlign.GetBestRMS(prb, ref, map=maps)
    return rmsd, mcs