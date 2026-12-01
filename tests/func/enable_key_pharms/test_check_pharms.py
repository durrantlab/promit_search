
""" Status: working on it """

import pytest
from pathlib import Path
import os
from promit_search.io import json as pms_json
import warnings
with warnings.catch_warnings(record=True):
    import prolif as plf
    from rdkit import Chem

from promit_search.func.enable_key_pharms.lib.check_pharms.get_valid_pharms import get_valid_pharms
from promit_search.func.enable_key_pharms.lib.setup_prolif_setts import setup_prolif_setts
from promit_search.func.enable_key_pharms.lib.find_interactions import find_interactions
from promit_search.func.enable_key_pharms.lib.check_pharms.update_pharm import update_pharm

LOCAL_DIR = Path(os.path.dirname(__file__))

def test_get_valid_pharms1(find_pharms_op):
    # check it returns all false if there are no interactions found
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    supplier = Chem.SDMolSupplier(
        str(find_pharms_op / "mole5.sdf"), sanitize=True, removeHs=False, strictParsing=True
    )
    result = get_valid_pharms(pharms, supplier[0], {})
    for bl in result:
        assert(not bl)
    assert(len(result) == len(pharms["points"]))

def test_get_valid_pharms2(find_pharms_op):
    # check it returns all true if there are every interaction found
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    supplier = Chem.SDMolSupplier(
        str(find_pharms_op / "mole5.sdf"), sanitize=True, removeHs=False, strictParsing=True
    )
    inter_dict = {"Hydrophobic":list(range(1,37)), "PiStacking":list(range(1,37)),
        "HBDonor":list(range(1,37)), "HBAcceptor":list(range(1,37))}
    result = get_valid_pharms(pharms, supplier[0], inter_dict)
    for bl in result:
        assert(bl)
    assert(len(result) == len(pharms["points"]))

def test_get_valid_pharms3(find_pharms_op, protein_file):
    # real situation check. Make sure some on and off

    protein_file: Path = Path(protein_file).resolve()
    rdkit_prot = Chem.MolFromPDBFile(str(protein_file), removeHs=False)
    protein_mol = plf.Molecule(rdkit_prot)
    prolif_settings = setup_prolif_setts({})
    inter_dict = find_interactions((find_pharms_op / "mole5.sdf"), 
        protein_mol, prolif_settings)

    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    supplier = Chem.SDMolSupplier(
        str(find_pharms_op / "mole5.sdf"), sanitize=True, removeHs=False, strictParsing=True
    )
    result = get_valid_pharms(pharms, supplier[0], inter_dict)
    assert(result.count(True) > 3)
    assert(result.count(False) > 3)
    assert(len(result) == len(pharms["points"]))

def test_get_valid_pharms4(find_pharms_op, protein_file):
    # check that a H-bond acceptor pharmacophore is correctly enbled
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    supplier = Chem.SDMolSupplier(
        str(find_pharms_op / "mole5.sdf"), sanitize=True, removeHs=False, strictParsing=True
    )
    inter_dict = {"HBAcceptor":[23]}
    result = get_valid_pharms(pharms, supplier[0], inter_dict)
    assert(result[5])
    assert(not result[6])

def test_get_valid_pharms5(find_pharms_op, protein_file):
    # check that a H-bond donor pharmacophore is correctly enbled
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    supplier = Chem.SDMolSupplier(
        str(find_pharms_op / "mole5.sdf"), sanitize=True, removeHs=False, strictParsing=True
    )
    inter_dict = {"HBDonor":[3,4]}
    result = get_valid_pharms(pharms, supplier[0], inter_dict)
    assert(result[4])
    assert(result.count(True) == 1)

def test_get_valid_pharms6(find_pharms_op, protein_file):
    # check that a pipi pharmacophore is correctly enbled
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    supplier = Chem.SDMolSupplier(
        str(find_pharms_op / "mole5.sdf"), sanitize=True, removeHs=False, strictParsing=True
    )
    inter_dict = {"PiStacking":[16,17,18,19,20,21]}
    result = get_valid_pharms(pharms, supplier[0], inter_dict)
    assert(result[1])
    assert(result.count(True) == 1)

def test_get_valid_pharms7(find_pharms_op, protein_file):
    # check that a hydrophobic ring pharmacophore is correctly enbled
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    supplier = Chem.SDMolSupplier(
        str(find_pharms_op / "mole5.sdf"), sanitize=True, removeHs=False, strictParsing=True
    )
    inter_dict = {"Hydrophobic":[16,17,18,19,20,21]}
    result = get_valid_pharms(pharms, supplier[0], inter_dict)
    assert(result[11])
    assert(result.count(True) == 1)

def test_get_valid_pharms8(find_pharms_op, protein_file):
    # check that a hydrophobic single pharmacophore is correctly enbled
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    supplier = Chem.SDMolSupplier(
        str(find_pharms_op / "mole5.sdf"), sanitize=True, removeHs=False, strictParsing=True
    )
    inter_dict = {"Hydrophobic":[14]}
    result = get_valid_pharms(pharms, supplier[0], inter_dict)
    assert(result[14])
    assert(result.count(True) == 1)

def test_get_valid_pharms8(find_pharms_op, protein_file):
    # check that a hydrophobic single pharmacophore is correctly enbled
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    supplier = Chem.SDMolSupplier(
        str(find_pharms_op / "mole5.sdf"), sanitize=True, removeHs=False, strictParsing=True
    )
    inter_dict = {"Hydrophobic":[34,35]}
    result = get_valid_pharms(pharms, supplier[0], inter_dict)
    assert(result[15])
    assert(result.count(True) == 1)


def test_update_pharms1(find_pharms_op):
    # check that if result is 100% True, it is unchanged
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    result = [True]*16
    new_pharms = update_pharm(pharms, result)
    for item in new_pharms["points"]:
        assert(item["enabled"])

def test_update_pharms2(find_pharms_op):
    # check that if result is 100% False, it is unchanged
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    result = [False]*16
    new_pharms = update_pharm(pharms, result)
    for item in new_pharms["points"]:
        assert(not item["enabled"])

def test_update_pharms3(find_pharms_op):
    # check if 1 is true, that is changed
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    result = [False]*16
    result[5] = True
    new_pharms = update_pharm(pharms, result)
    for index, item in enumerate(new_pharms["points"]):
        if not index == 5:
            assert(not item["enabled"])
        else:
            assert(item["enabled"])

def test_update_pharms4(find_pharms_op):
    # check if 3 is true, that is changed
    pharms: dict = pms_json.load(find_pharms_op / "mole5.json")
    result = [False]*16
    result[5] = True
    result[8] = True
    result[10] = True
    new_pharms = update_pharm(pharms, result)
    for index, item in enumerate(new_pharms["points"]):
        if not (index == 5 or index==8 or index==10):
            assert(not item["enabled"])
        else:
            assert(item["enabled"])