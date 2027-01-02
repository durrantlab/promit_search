
""" Status: working on it """

import pytest
from pathlib import Path
import os
import json

from promit_search.func.pharm_search.search_lib.iter_pharm import iter_pharm

LOCAL_DIR = Path(os.path.dirname(__file__))

def test_initilization1(main_input_dir):
    obj: iter_pharm = init_1(main_input_dir)
    # check JSON stored is same
    pharm_json: Path = (main_input_dir / "pharm_search" / "part2_op_1.json").resolve()
    with open(pharm_json, "r", encoding="utf-8") as f:
        assert(obj.ORIG_JSON == json.loads(f.read()))
    # check that list of indexes for each pharm type is accurate
    assert(len(obj.indexes_of_type) == 4)
    assert(len(obj.indexes_of_type["Hydrophobic"]) == 3)
    assert(len(obj.indexes_of_type["Hydrogen"]) == 2)
    assert(len(obj.indexes_of_type["Aromatic"]) == 1)
    assert(len(obj.indexes_of_type["Ion"]) == 0)
    # check the iteration type is set up
    assert(len(obj.iter_num_type) == 4)
    assert(len(obj.iter_num_type["Hydrophobic"]) == 3)
    assert(len(obj.iter_num_type["Hydrogen"]) == 2)
    assert(len(obj.iter_num_type["Aromatic"]) == 1)
    assert(len(obj.iter_num_type["Ion"]) == 0)

def test_initilization2(main_input_dir):
    obj: iter_pharm = init_2(main_input_dir)
    # check JSON stored is same
    pharm_json: Path = (main_input_dir / "pharm_search" / "part2_op_2.json").resolve()
    with open(pharm_json, "r", encoding="utf-8") as f:
        assert(obj.ORIG_JSON == json.loads(f.read()))
    # check that list of indexes for each pharm type is accurate
    assert(len(obj.indexes_of_type) == 4)
    assert(len(obj.indexes_of_type["Hydrophobic"]) == 3)
    assert(len(obj.indexes_of_type["Hydrogen"]) == 1)
    assert(len(obj.indexes_of_type["Aromatic"]) == 0)
    assert(len(obj.indexes_of_type["Ion"]) == 0)
    # check the iteration type is set up
    assert(len(obj.iter_num_type) == 4)
    assert(len(obj.iter_num_type["Hydrophobic"]) == 3)
    assert(len(obj.iter_num_type["Hydrogen"]) == 1)
    assert(len(obj.iter_num_type["Aromatic"]) == 0)
    assert(len(obj.iter_num_type["Ion"]) == 0)

def test_next_iter1(main_input_dir):
    obj: iter_pharm = init_1(main_input_dir)
    # check that new iteration is valid
    assert(obj.next_iter())
    # check iter_num_type is accurate
    assert(obj.iter_num_type["Hydrophobic"] == [1,0,0])
    assert(obj.iter_num_type["Hydrogen"] == [0,0])
    assert(obj.iter_num_type["Aromatic"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    # iteration 2
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [0,1,0])
    assert(obj.iter_num_type["Hydrogen"] == [0,0])
    assert(obj.iter_num_type["Aromatic"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [0,0,1])
    assert(obj.iter_num_type["Hydrogen"] == [0,0])
    assert(obj.iter_num_type["Aromatic"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [1,1,0])
    assert(obj.iter_num_type["Hydrogen"] == [0,0])
    assert(obj.iter_num_type["Aromatic"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [1,0,1])
    assert(obj.iter_num_type["Hydrogen"] == [0,0])
    assert(obj.iter_num_type["Aromatic"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [0,1,1])
    assert(obj.iter_num_type["Hydrogen"] == [0,0])
    assert(obj.iter_num_type["Aromatic"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [1,1,1])
    assert(obj.iter_num_type["Hydrogen"] == [0,0])
    assert(obj.iter_num_type["Aromatic"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [0,0,0])
    assert(obj.iter_num_type["Aromatic"] == [1])
    assert(obj.iter_num_type["Hydrogen"] == [0,0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [1,0,0])
    assert(obj.iter_num_type["Aromatic"] == [1])
    assert(obj.iter_num_type["Hydrogen"] == [0,0])
    assert(obj.iter_num_type["Ion"] == [])

def test_next_iter2(main_input_dir):
    obj: iter_pharm = init_2(main_input_dir)
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [1])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [0,0,0])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [1,0,0])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [1])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [1,0,0])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [0,1,0])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [1])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [0,1,0])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [0,0,1])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [1])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [0,0,1])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [1,1,0])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [1])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [1,1,0])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [1,0,1])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [1])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [1,0,1])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [0,1,1])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [1])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [0,1,1])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [1,1,1])
    assert(not obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [1])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [1,1,1])
    assert(not obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [0])
    assert(obj.iter_num_type["Ion"] == [])
    assert(obj.iter_num_type["Aromatic"] == [])
    assert(obj.iter_num_type["Hydrophobic"] == [0,0,0])

def test_next_iter3(main_input_dir):
    obj: iter_pharm = init_3(main_input_dir)
    print(obj.enabled_count())
    assert(obj.next_iter())
    print(obj.enabled_count())
    assert(obj.iter_num_type["Hydrophobic"] == [1,0,0])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [0,1,0])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [0,0,1])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrophobic"] == [0,0,0])
    assert(obj.iter_num_type["Hydrogen"] == [1,0])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [0,1])
    assert(obj.next_iter())
    assert(obj.iter_num_type["Hydrogen"] == [0,0])
    assert(obj.iter_num_type["Aromatic"] == [1])
    assert(not obj.next_iter())

def test_next_iter4(main_input_dir):
    obj: iter_pharm = init_4(main_input_dir)
    assert(obj.next_iter())
    assert(obj.next_iter())
    assert(obj.next_iter())
    assert(obj.next_iter())
    assert(not obj.next_iter())

def test_create_dict1(main_input_dir):
    obj: iter_pharm = init_1(main_input_dir)
    jsn = obj.create_json_dict()
    assert(jsn == obj.ORIG_JSON)
    assert(obj.next_iter())
    jsn2 = obj.create_json_dict()
    count = 0
    for point in jsn2["points"]:
        if point["name"] == "Hydrophobic" and point["enabled"]:
            count = count+1
    print(obj)
    assert(count==2)
    assert(obj.next_iter())
    jsn3 = obj.create_json_dict()
    count = 0
    for point in jsn3["points"]:
        if point["name"] == "Hydrophobic" and point["enabled"]:
            count = count+1
    assert(count==2)
    assert(jsn2 != jsn3)
    assert(obj.next_iter())
    assert(obj.next_iter())
    jsn3 = obj.create_json_dict()
    count = 0
    for point in jsn3["points"]:
        if point["name"] == "Hydrophobic" and point["enabled"]:
            count = count+1
    print(obj.indexes_of_type)
    print(obj.iter_num_type)
    assert(count==1)

def test_create_dict2(main_input_dir):
    obj: iter_pharm = init_2(main_input_dir)
    jsn = obj.create_json_dict()
    assert(jsn == obj.ORIG_JSON)
    assert(obj.next_iter())
    jsn2 = obj.create_json_dict()
    count = 0
    for point in jsn2["points"]:
        if point["name"] == "HydrogenDonor" and point["enabled"]:
            count = count+1
    assert(count==0)
    assert(obj.next_iter())
    jsn2 = obj.create_json_dict()
    count = 0
    for point in jsn2["points"]:
        if point["name"] == "HydrogenDonor" and point["enabled"]:
            count = count+1
    assert(count==1)
    assert(obj.next_iter())
    jsn2 = obj.create_json_dict()
    count = 0
    for point in jsn2["points"]:
        if point["name"] == "Hydrophobic" and point["enabled"]:
            count = count+1
    assert(count==2)

def test_print_curr_json(main_input_dir):
    obj: iter_pharm = init_2(main_input_dir)
    # test no edits is the same
    pharm_json = (main_input_dir / "pharm_search" / "part2_op_2.json").resolve()
    op_json = obj.print_curr_json()
    with open(pharm_json, "r", encoding="utf-8") as f:
        with open(op_json, "r") as f2:
            assert(json.loads(f2.read()) == json.loads(f.read()))
    # test iter 2 is good
    obj.next_iter()
    op_json = obj.print_curr_json()
    with open(op_json, "r") as f2:
        jsn = json.loads(f2.read())
    count = 0
    for point in jsn["points"]:
        if point["name"] == "Hydrogen" and point["enabled"]:
            count = count+1
    assert(count==0)

def init_1(main_input_dir) -> iter_pharm:
    pharm_json: Path = (main_input_dir / "pharm_search" / "part2_op_1.json").resolve()
    op_dir: Path = (LOCAL_DIR / "output" / "iter_pharm").resolve()
    disable_order: list[str] = ["Hydrophobic","Aromatic","Hydrogen","Ion"]
    return iter_pharm(pharm_json, op_dir, disable_order, 0, -1, 1)

def init_2(main_input_dir) -> iter_pharm:
    pharm_json: Path = (main_input_dir / "pharm_search" / "part2_op_2.json").resolve()
    op_dir: Path = (LOCAL_DIR / "output" / "iter_pharm").resolve()
    disable_order: list[str] = ["Hydrogen","Ion", "Aromatic", "Hydrophobic"]
    return iter_pharm(pharm_json, op_dir, disable_order, 5, -1, 1)

def init_3(main_input_dir) -> iter_pharm:
    pharm_json: Path = (main_input_dir / "pharm_search" / "part2_op_1.json").resolve()
    op_dir: Path = (LOCAL_DIR / "output" / "iter_pharm").resolve()
    disable_order: list[str] = ["Hydrophobic","Aromatic","Hydrogen","Ion"]
    return iter_pharm(pharm_json, op_dir, disable_order, 0, -1, 5)

def init_4(main_input_dir) -> iter_pharm:
    pharm_json: Path = (main_input_dir / "pharm_search" / "part2_op_1.json").resolve()
    op_dir: Path = (LOCAL_DIR / "output" / "iter_pharm").resolve()
    disable_order: list[str] = ["Hydrophobic","Aromatic","Hydrogen","Ion"]
    return iter_pharm(pharm_json, op_dir, disable_order, 0, 1, 1)
