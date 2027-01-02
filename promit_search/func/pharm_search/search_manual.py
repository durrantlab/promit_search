
"""Organizes manual search of a single pharmacophore
"""

from pathlib import Path
from loguru import logger

import warnings
with warnings.catch_warnings(record=True):
    from rdkit import Chem
    from rdkit.Chem.rdchem import Mol

from .search_lib.iter_pharm import iter_pharm
from .search_lib.update_hash import update_hash
from .search_lib.user_input import user_input
from .search_lib.create_sorted_list import create_sorted_list
from .search_lib.create_sorted_sdf import create_sorted_sdf


def search_manual(json_input: Path, initial_molecule: Chem.Mol, sdf_output: Path, 
    csv_output: Path, hit_target: int, temp_input: Path, rmsd_cutoff: float, disable_order: list[str],
    seed: int, max_disable: int, min_enable: int):
    """Takes in a pharmacophore JSON and the initial molecule. Gets user to run
    website-searches for a variety of different pharmacophores until hit_target reached or then
    cancel.
    
    Returns a CSV with the list of found molecules in common substructure RMSD order and
    an concat SDF of all the molecules.

    Args:
        json_input: the pharmacophore list being used
        initial_molecule: RDKit molecule that pharmacophore list is based on
        sdf_output: where the concat SDF is stored
        csv_output: where the CSV is stored
        hit_target: the goal number of molecules
        temp_input: folder where program generated pharmacophores are placed,
            and the user downloads pharmits SDFs
        rmsd_cutoff: the highest allowed RMSD for a molecule
            Calculated via common substructure
        disable_order: order pharamcophore types are disabled in
            Default: ['hydrophobic', 'pipi', 'h-bond', 'electrostatic']
        seed: seed used for determining order of pharm disabling
        max_disable: the maximum number of pharmacophores to disable
        min_enable: the minimum number of pharmacophores to be enabled
    """
    # create iter pharm object
    pharm_obj: iter_pharm = iter_pharm(json_input, temp_input, disable_order, seed, max_disable, min_enable)
    # create HashMap, mole_name --> RDKit
    mole_hash: dict[str, Chem.Mol] = {}
    # Loop until hit target reached
    valid_iter = True
    while (len(mole_hash) < hit_target or hit_target == 0) and valid_iter:
        # create pharmacohore JSON
        curr_json: Path = pharm_obj.print_curr_json()
        # get user to upload, validate, and return results of the search
        (sdfs, sdf_path) = user_input(curr_json.stem, curr_json, temp_input)
        if sdfs == None:
            break
        # update hash with new molecules
        mole_hash: dict[str, Mol] = update_hash(mole_hash, sdfs, initial_molecule, rmsd_cutoff)
        # delete JSON and SDF
        curr_json.unlink()
        sdf_path.unlink()
        # next iteration
        valid_iter = pharm_obj.next_iter()
    # create sorted list and the csv
    sorted_mol_list: list[Mol] = create_sorted_list(mole_hash, csv_output)
    # create concat SDF in RMSD order
    create_sorted_sdf(sorted_mol_list, sdf_output)
