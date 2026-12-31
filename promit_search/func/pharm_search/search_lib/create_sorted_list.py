from loguru import logger
from pathlib import Path

import warnings
with warnings.catch_warnings(record=True):
    from rdkit import Chem


def create_sorted_list(mole_rmsd_hash: dict[str, Chem.Mol], csv_file: Path) -> list[Chem.Mol]:
    """Using the hashmap, creates a list of each molecule in order from
    smallest to largest rmsd. then prints to csv

    Args:
        mole_rmsd_hash: hashmap that maps Chem name to an RDKit molecule.
            RDKit moelcule holds rmsd as a property
        csv_file: where the list will be written too

    Returns:
        List of molecules in order from smallest to largest RMSD
    """
    # sort the list
    sorted_list: list[Chem.Mol] = sorted(list(mole_rmsd_hash.values()), key=lambda x: float(x.GetProp("rmsd")))
    # create csv
    with open(csv_file, "w") as f:
        f.write("name,rsmd")
        for mole in sorted_list:
            name = mole.GetProp("_Name").strip()
            rmsd = mole.GetProp("rmsd")
            f.write("\n{},{}".format(name,rmsd))
    return sorted_list