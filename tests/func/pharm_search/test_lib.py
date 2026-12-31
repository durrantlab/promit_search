
""" Status: working on it """

import pytest
from pathlib import Path
import os

from promit_search.func.pharm_search.search_lib.validate_given_sdf import validate_given_sdf

LOCAL_DIR = Path(os.path.dirname(__file__))

def test_validate_given_sdf1(main_input_dir):
    input_dir: Path = (main_input_dir / "pharm_search").resolve()
    # test if no sdf
    assert(validate_given_sdf(input_dir / "user_input3")[0] == None)

    # test if multiple sdf
    assert(validate_given_sdf(input_dir / "user_input2")[0] == None)

    # test if invalid sdf
    assert(validate_given_sdf(input_dir / "user_input3")[0] == None)

    # test if valid sdf
    assert(validate_given_sdf(input_dir / "user_input1")[0] != None)
    assert(validate_given_sdf(input_dir / "user_input1")[1] == (input_dir / "user_input1" / "mol0.sdf").resolve())



