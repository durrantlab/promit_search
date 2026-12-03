
from pathlib import Path
from loguru import logger

from .search_lib.iter_pharm import iter_pharm
from .search_lib.validate_given_sdf import validate_given_sdf
from .search_lib.update_csv import update_csv

def search_manual(hit_target: int, json_input: Path, sdf_output: Path, 
    csv_output: Path, temp_input: Path, temp_store: Path, disable_order: list[str]):
    """Will take a single JSON and run a manual website-based
    pharmacophore search of it. 
    
    Final result is concat SDF of all results and csv that lists
    them. They will be sorted based on RMSD to input pharmacophores.
    """
    # create iter pharm object
    pharm_obj: iter_pharm = iter_pharm(json_input, temp_input)

    # Loop until hit target reached
    hits = 0
    iteration = 1
    while hits < hit_target:
        # create pharmacohore JSON
        curr_json: Path = pharm_obj.write_curr_json()
        # wait until hits put into file
        while True:
            mess: str = "Search #{} for {} put into {}. \
            Upload to pharmit server, search, and put hits into same folder. Then \
            Click enter here.".format(iteration, json_input.name, temp_input)
            logger.info(mess)
            input()
            # validate input. Break if good. Errors messages inside it.
            given_sdf: Path | None = validate_given_sdf()
            if given_sdf != None:
                break
        # delete json
        curr_json.unlink()
        # update csv
        update_csv(given_sdf, csv_output, hit_target)
        # move hits to temp

    # create ordered concat SDF

    # move CSV from temp

    # delete temp stuff
