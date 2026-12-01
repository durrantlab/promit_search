import pytest
from pathlib import Path
import os
from promit_search.io import json as pms_json
import warnings
with warnings.catch_warnings(record=True):
    import prolif as plf
    from rdkit import Chem

from promit_search.func.enable_key_pharms.main import main
from promit_search.io import json as pms_json

LOCAL_DIR = Path(os.path.dirname(__file__))


def test_main1(find_pharms_op1, protein_file, dict_check):
    # check for simple case, that outputs are created and make some sense
    input_dir: Path = find_pharms_op1
    protein_file: Path = protein_file
    output_dir: Path = LOCAL_DIR / "output" / "main1"
    main(input_dir, protein_file, output_dir)
    # checks that file exists
    output_json = (output_dir / "mole5.json").resolve()
    assert(output_json.exists())
    # checks file has correct format
    pharms: dict = pms_json.load(output_json)
    assert(dict_check(pharms,{"points":[]}))
    correct_keys = {"enabled":0,"name":0,"radius":0,"size":0,"x":0,"y":0,"z":0}
    for point in pharms["points"]:
        assert(dict_check(point,correct_keys))
    # checks some are enabled and disabled
    true_count = 0
    false_count = 0
    for point in pharms["points"]:
        if point["enabled"]:
            true_count = true_count + 1
        else:
            false_count = false_count + 1
    assert(true_count > 1)
    assert(false_count > 4)
