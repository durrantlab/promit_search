
"""Creates a sorted list of molecules based on RMSD
and writes a CSV of the order 
"""

from loguru import logger
from pathlib import Path

import warnings
with warnings.catch_warnings(record=True):
    from rdkit import Chem


def create_sorted_list(mole_hash: dict[str, Chem.Mol], csv_file: Path) -> list[Chem.Mol]:
    """Using the hashmap, creates a list of each molecule in order from
    smallest to largest rmsd. then prints to csv

    Args:
        mole_hash: hashmap that maps Chem name to an RDKit molecule.
            RDKit moelcule holds rmsd as a property
        csv_file: where the list will be written too

    Returns:
        List of molecules in order from smallest to largest RMSD
    """
    # sort the list
    sorted_list: list[Chem.Mol] = sorted(list(mole_hash.values()), key=lambda x: float(x.GetProp("rmsd")))
    # create csv
    with open(csv_file, "w") as f:
        f.write("index,name,rsmd")
        for (index, mole) in enumerate(sorted_list):
            name = mole.GetProp("_Name").strip()
            rmsd = mole.GetProp("rmsd")
            f.write("\n{},{},{}".format(index+1,name,rmsd))
    logger.info("Wrote molecules to csv: {}".format(csv_file.name))
    return sorted_list