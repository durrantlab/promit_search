
from pathlib import Path
from loguru import logger

from promit_search.io import gen
from promit_search.io import json
from promit_search.io import sdf

from promit_search.func.enable_key_pharms.lib.match_sdf_json import match_sdf_json

def link_JSON_mole(input_JSON_dir: Path | str, input_mole_dir: Path | str) -> dict[Path, Path]:
    """Will take a directory of JSONs and a directory of mols. Validate all
    files in both. Then link JSON to SDF based on if the stem is the same

    Args:
        input_JSON_dir: directory holding all pharmacophore JSONs
        input_mole_dir: directory holding all seed SDF molecules

    Returns:
        Dictionary that matches each SDF file --> JSON file
    """
    # validate JSON
    input_JSON_dir: Path = Path(input_JSON_dir).resolve()
    gen.dir_verify(input_JSON_dir)
    valid_dict: dict = {"points":["x","y","z","enabled","name"]}
    input_jsons: list[Path] = gen.validate_files_rec(input_JSON_dir, "json", 
                                json.validate, {"keys_dict": valid_dict})
    # validate SDF
    input_mole_dir: Path = Path(input_mole_dir).resolve()
    gen.dir_verify(input_mole_dir)
    input_sdfs: list[Path] = gen.validate_files_rec(input_mole_dir, "sdf", 
                                sdf.validate)
    # link the files
    result: dict[Path, Path] = match_sdf_json(input_sdfs, input_jsons)
    return result