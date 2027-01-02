
"""Takes mostly validated inputs and runs manual search on all of them 
"""

from pathlib import Path
from loguru import logger


from promit_search.io import gen
from promit_search.io import json

import warnings
with warnings.catch_warnings(record=True):
    from rdkit import Chem
    from rdkit.Chem.rdchem import Mol

from .get_op_path import get_op_path
from .search_manual import search_manual

def manual_loop(input: dict[Path, Path], input_parent: Path, output_dir: Path, temp_input: str | Path | None, 
    flatten: bool, hit_target: int, rmsd_cutoff: float, disable_order: list, seed: int, 
    max_disable: int, min_enable: int) -> None:
    """Will take a list of pharmacophore JSONS and their respective molecules, and run
    a manual search on all of them

    Args:
        input: each pharmacophore JSON and initial molecule pair
            Already validated
        input_parent: the parent directory that holds all inputs
            Already validated
        output_dir: root dir where the CSV and SDF will be placed for all molecules
            Already validated
        temp_input: where JSON for user to upload and downloaded SDF are placed
            Not validated
        flatten: if the output directory removes filed structure of input directory
        hit_target: the goal number of molecules
            Already validated
        rmsd_cutoff: largest allowed RMSD for a found molecule
        disable_order: order pharamcophore types are disabled in
            Default: ['hydrophobic', 'pipi', 'h-bond', 'electrostatic']
        seed: seed used for determining order of pharm disabling
        max_disable: the maximum number of pharmacophores to disable
        min_enable: the minimum number of pharmacophores to be enabled

    Raises:
        Exception: If there is no valid temp input directory given
    """
    # verify and create temp input
    if temp_input == None:
        raise Exception("Need a valid temp input dir")
    else:
        temp_input: Path = Path(temp_input).resolve()
        gen.dir_verify(temp_input, True)
    # go through the jsons
    for (json_input, initial_molecule) in input.items():
        sdf_output, csv_output = get_op_path(output_dir, input_parent, json_input, flatten)
        if not flatten:
            gen.dir_create(sdf_output.parent)
        initial_molecule: Mol = Chem.MolFromMolFile(str(initial_molecule), removeHs=False)
        search_manual(json_input, initial_molecule, sdf_output, csv_output, hit_target, temp_input, rmsd_cutoff, disable_order, seed, max_disable, min_enable)
