
"""Takes list of pharmacophores and their seed molecules and runs an
pharmacophore searches until reaching a certain number or running out. 
"""

from pathlib import Path
from loguru import logger

from promit_search.io import gen
from promit_search.io import json

from .get_op_path import get_op_path
from .manual_loop import manual_loop
from .link_JSON_mole import link_JSON_mole


def main(type: str, input_JSON_dir: str | Path, input_mole_dir: str | Path, output_dir: str | Path,
         temp_input_dir: str | Path | None = None, hit_target: int = 2000, rmsd_cutoff: float = 2.0,
         disable_order: list[str] = ["Hydrophobic","Aromatic","Hydrogen","Ion"], seed: int = 135901, 
         max_disable: int = -1, min_enable: int = 3, flatten: bool = True, 
         create_dir: bool = True):
    """Will take a directory with pharmacophore JSONs, and run an iterative
    pharmacophore search on them. Means it will keep searching until
    reaching 'hit_target' unique molecules.

    All data is placed in output_directory. Concat SDF with sorted results and name
    of the input JSON, and CSV with list of found molecules sorted and name of input JSON.

    Sorted order is based on RMSD to pharmacophore structure

    Args:
        type: how pharmit will be run. 2 options, otherwise errors:
            "local": will run local installation of pharmit. Needs database
            "manual": will require user to manually upload JSONs and
                download hits from pharmit webserver
        input_JSON_dir: the directory where input pharmacophore JSONS are stored
        input_mole_dir: directory where the seed molecules for pharmacophores are stored
            Each seed molecule must have same file name (but .sdf ending) as its
            respective pharmacophore JSON
        output_dir: the directory where all sdf / cvs will be placed
        temp_input_dir: if manual, this is where JSONs to be uploaded, and 
            downloaded SDFs ae placed
        hit_target (optional): the number of hits for each JSON to find
            If 0 is given, means will give all possible hits. Will complete all iterations.
            Default: 2000
        rmsd_cutoff (optional): the maximum RMSD for each, found using common substructure in RDKit.
            In units of angstroms
            If 0 is given, means will give all hits. 
            Default: 2.0
        disable_order (optional): if the initial pharmacophore search does not return enough
            molecules, it will start disabling them. This is order it is
            Default: ["Hydrophobic","Aromatic","Hydrogen","Ion"]
        seed (optional): seed to use when determining which pharmacophores to disable
            Default: 135901
        max_disable (optional): maximum number of pharmacophores that can be disabled
            -1 means any number can be disabled
            Default: -1.
        min_enable (optional): the minimum number of pharmacophores to be enabled
            Default: 3
        flatten (optional): if the directory structure of input is copied, or if all final
            JSONs are put into root directory
            Default: true
        create_dir (optional): if the output directory will be created if it does not
            exist
            Default: true
    """
    # verify basic inputs
    if not type in ["local", "manual"]:
        raise Exception("Invalid type input")
    if hit_target < 0:
        raise Exception("Invalid hit target value")
    if rmsd_cutoff < 0:
        raise Exception("Invalid hit RMSD cutoff")
    if disable_order:
        pass # ONCE IMPLEMENTED, CREATE THIS CHECK!!!
    output_dir: Path = Path(output_dir).resolve()
    gen.dir_verify(output_dir, create_dir)
    # validate input directories and link JSON to molecule
    input_JSON_dir = Path(input_JSON_dir).resolve()
    input: dict[Path, Path] = link_JSON_mole(input_JSON_dir, input_mole_dir)
    # run search
    if type == "manual":
        logger.info("Starting pharmacophore search..")
        manual_loop(input, input_JSON_dir, output_dir, temp_input_dir, flatten, hit_target, 
            rmsd_cutoff, disable_order, seed, max_disable, min_enable)
    if type == "local":
        pass