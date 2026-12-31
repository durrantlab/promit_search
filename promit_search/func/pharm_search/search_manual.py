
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

def search_manual(hit_target: int, json_input: Path, initial_molecule: Chem.Mol, sdf_output: Path, 
    csv_output: Path, temp_input: Path, temp_store: Path, disable_order: list[str]):
    """Will take a single JSON and run a manual website-based
    pharmacophore search of it. 
    
    Final result is concat SDF of all results and csv that lists
    them. They will be sorted based on RMSD to input pharmacophores.
    """
    # create iter pharm object
    pharm_obj: iter_pharm = iter_pharm(json_input, temp_input)
    # create HashMap, mole_name --> RMSD
    mole_rmsd_hash: dict[str, Chem.Mol] = {}
    # Loop until hit target reached
    while len(mole_rmsd_hash) < hit_target or hit_target == 0:
        # create pharmacohore JSON
        curr_json: Path = pharm_obj.write_curr_json()
        # get user to upload, validate, and return results of the search
        (sdfs, sdf_path) = user_input(pharm_obj.dis_list_to_str(), curr_json, temp_input)
        if sdfs == None:
            break
        # update hash with new molecules
        mole_rmsd_hash: dict[str, Mol] = update_hash(mole_rmsd_hash, sdfs, initial_molecule)
        # delete JSON and SDF
        curr_json.unlink()
        sdf_path.unlink()
    # create sorted list and the csv
    sorted_mol_list: list[Mol] = create_sorted_list(mole_rmsd_hash, csv_output)
    # create concat SDF in RMSD order
    create_sorted_sdf(sorted_mol_list, sdf_output)