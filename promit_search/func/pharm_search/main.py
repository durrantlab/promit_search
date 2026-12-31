from numpy.lib.user_array import temp

from pathlib import Path
from loguru import logger


from promit_search.io import gen
from promit_search.io import json


from .get_op_path import get_op_path
from .manual_loop import manual_loop

def main(type: str, input_dir: str | Path, output_dir: str | Path,
         temp_input_dir: str | Path | None = None, hit_target: int = 2000, RMSD_cutoff: float = 2.0,
         disable_order: list[str] = [], flatten: bool = True, create_dir: bool = True):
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
        input_dir: the directory where input pharmacophore JSONS are stored
        output_dir: the directory where all sdf / cvs will be placed
        temp_input_dir: if manual, this is where JSONs to be uploaded, and 
            downloaded SDFs ae placed
        hit_target: the number of hits for each JSON to find
            If 0 is given, means will give all possible hits. Will complete all iterations.
        RMSD_cutoff: the maximum RMSD for each, found using common substructure in RDKit.
            In units of angstroms
            If 0 is given, means will give all hits. 
            Default: 2.0
        disable_order: if a pharmacophore search does not return enough
            molecules, it will start disabling them. This is order it is
            Default: ['hydrophobic', 'pipi', 'h-bond', 'electrostatic']
        flatten: if the directory structure of input is copied, or if all final
            JSONs are put into root directory
        create_dir: if the output directory will be created if it does not
            exist
    """
    # verify basic inputs
    if not type in ["local", "manual"]:
        raise Exception("Invalid type input")
    if hit_target < 0:
        raise Exception("Invalid hit target value")
    if RMSD_cutoff < 0:
        raise Exception("Invalid hit RMSD cutoff")
    if disable_order:
        pass # ONCE IMPLEMENTED, CREATE THIS CHECK!!!
    output_dir: Path = Path(output_dir).resolve()
    gen.dir_verify(output_dir, create_dir)
    # validate input dir / files
    input_dir: Path = Path(input_dir).resolve()
    gen.dir_verify(input_dir)
    valid_dict: dict = {"points":["x","y","z","enabled","name"]}
    input_jsons: list[Path] = gen.validate_files_rec(input_dir, "json", 
                                json.validate, {"keys_dict": valid_dict})
    # setup the storage temp
    storage_temp: Path = (output_dir / "temp_storage_l178js801ga").resolve()
    # for each json, run the search
    gen.dir_verify(storage_temp, True)
    if type == "manual":
        manual_loop(input_jsons, output_dir, temp_input_dir, input_dir,
            flatten, hit_target, storage_temp, disable_order)
    if type == "local":
        pass
    # clear temps