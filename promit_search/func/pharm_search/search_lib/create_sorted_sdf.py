
"""Takes the moles sorted by RMSD and writes them into 1 SDF in that order 
"""

from loguru import logger
from pathlib import Path

import warnings
with warnings.catch_warnings(record=True):
    from rdkit import Chem


def create_sorted_sdf(sorted_mols: list[Chem.Mol], sdf_file: Path):
    """Takes the moles sorted by RMSD and writes them into 1 SDF in that order

    Args:
        sorted_mols: list of molecule in order of RMSD
        sdf_file: where the concat sdf will be placed
    """
    with Chem.SDWriter(sdf_file) as writer:
        for mol in sorted_mols:
            writer.write(mol)
    logger.info("Wrote molecules to sdf: {}".format(sdf_file.name))
