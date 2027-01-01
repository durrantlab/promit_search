
""" Status: working on it """

import pytest
from pathlib import Path
import os
import csv

from rdkit import Chem

from promit_search.func.pharm_search.search_lib.validate_given_sdf import validate_given_sdf
from promit_search.func.pharm_search.search_lib.update_hash import update_hash
from promit_search.func.pharm_search.search_lib.create_sorted_list import create_sorted_list
from promit_search.func.pharm_search.search_lib.create_sorted_sdf import create_sorted_sdf

from promit_search.io import sdf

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



def test_update_hash(main_input_dir):
    input_dir: Path = (main_input_dir / "pharm_search").resolve()
    template_path: Path = (input_dir / "template.sdf").resolve()
    template_mol = Chem.MolFromMolFile(str(template_path), removeHs=False)
    
    # create hash from nothing
    moles = validate_given_sdf(input_dir / "user_input1")[0]
    assert(isinstance(moles, Chem.SDMolSupplier))
    hash = update_hash(dict(), moles, template_mol, 2)
    assert(len(hash) == 4)

    # add identical
    hash2 = update_hash(hash, moles, template_mol, 2)
    assert(hash == hash2)

    # add completly new
    moles = validate_given_sdf(input_dir / "user_input5")[0]
    assert(isinstance(moles, Chem.SDMolSupplier))
    hash = update_hash(dict(), moles, template_mol, 2)
    assert(len(hash) == 3)
    moles = validate_given_sdf(input_dir / "user_input6")[0]
    assert(isinstance(moles, Chem.SDMolSupplier))
    hash = update_hash(hash, moles, template_mol, 2)
    assert(len(hash) == 4)

    # add some new
    moles = validate_given_sdf(input_dir / "user_input5")[0]
    assert(isinstance(moles, Chem.SDMolSupplier))
    hash2 = update_hash(dict(), moles, template_mol, 2)
    assert(len(hash2) == 3)
    moles = validate_given_sdf(input_dir / "user_input7")[0]
    assert(isinstance(moles, Chem.SDMolSupplier))
    hash2 = update_hash(hash2, moles, template_mol, 2)
    assert(len(hash2) == 4)
    assert(hash.keys() == hash2.keys())

def test_create_sorted_list(main_input_dir):
    # create the sorted list
    input_dir: Path = (main_input_dir / "pharm_search").resolve()
    csv_file: Path = (LOCAL_DIR / "output" / "op.csv").resolve()
    if csv_file.is_file():
        csv_file.unlink()
    template_path: Path = (input_dir / "template.sdf").resolve()
    template_mol = Chem.MolFromMolFile(str(template_path), removeHs=False)
    moles = validate_given_sdf(input_dir / "user_input1")[0]
    assert(isinstance(moles, Chem.SDMolSupplier))
    hash = update_hash(dict(), moles, template_mol, 2)
    sort_list = create_sorted_list(hash, csv_file)
   
    # check that it is actually in order
    rmsds = [float(m.GetProp("rmsd")) for m in sort_list]
    assert all(a <= b for a, b in zip(rmsds, rmsds[1:]))

    # check csv is created and has correct formatting
    assert(csv_file.is_file())
    with open(csv_file, newline="") as f:
        rows = list(csv.reader(f))
    assert len(rows) == 5
    assert all(len(r) == 2 for r in rows)

def test_sorted_sdf(main_input_dir):
    # create ordered sdf
    input_dir: Path = (main_input_dir / "pharm_search").resolve()
    csv_file: Path = (LOCAL_DIR / "output" / "op.csv").resolve()
    sdf_file: Path = (LOCAL_DIR / "output" / "op.sdf").resolve()
    if sdf_file.is_file():
        sdf_file.unlink()
    template_path: Path = (input_dir / "template.sdf").resolve()
    template_mol = Chem.MolFromMolFile(str(template_path), removeHs=False)
    moles = validate_given_sdf(input_dir / "user_input1")[0]
    assert(isinstance(moles, Chem.SDMolSupplier))
    hash = update_hash(dict(), moles, template_mol, 2)
    sort_list = create_sorted_list(hash, csv_file)
    create_sorted_sdf(sort_list, sdf_file)
    
    # check that it was created correctly
    assert(sdf.validate(sdf_file))

    # check that that SDF is correct length and RMSD is sorted
    suppl = Chem.SDMolSupplier(str(sdf_file), removeHs=False)
    mols = [m for m in suppl if m is not None]
    assert len(mols) == 4
    rmsds: list[float] = [float(m.GetProp("rmsd")) for m in mols]
    assert sorted(rmsds) == rmsds