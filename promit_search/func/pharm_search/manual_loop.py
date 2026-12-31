from pathlib import Path
from loguru import logger


from promit_search.io import gen
from promit_search.io import json


from .get_op_path import get_op_path
from .search_manual import search_manual

def manual_loop(input_jsons: list[Path], output_dir: Path, temp_input_dir: str | Path | None, 
    input_dir: Path, flatten: bool, hit_target: int, storage_temp: Path, disable_order: list):
    """_summary_

    Args:
        input_jsons: _description_
        output_dir: _description_
        temp_input_dir: 
        input_dir: _description_
        flatten: _description_
        hit_target: _description_
        storage_temp: _description_
        disable_order: _description_

    Raises:
        Exception: if the input temp given is invalid
    """
    # NEED TO ADD IN INITIAL MOLECULE STUFF

    
    # verify and create temp input
    if temp_input_dir == None:
        raise Exception("Need a valid temp input dir")
    else:
        temp_input_dir: Path = Path(temp_input_dir).resolve()
        gen.dir_verify(temp_input_dir, True)
    # go through the jsons
    for input_json in input_jsons:
        op_sdf, op_csv = get_op_path(output_dir, input_dir, input_json, flatten)
        if not flatten:
            gen.dir_create(op_sdf.parent)
        search_manual(hit_target, input_json, op_sdf, 
            op_csv, temp_input_dir, storage_temp, disable_order)