from pathlib import Path
import os
import warnings

with warnings.catch_warnings(record=True):
    import prolif as plf
    from rdkit import Chem

from promit_search.func.enable_key_pharms.main import main
from promit_search.func.enable_key_pharms.lib.setup_prolif_setts import setup_prolif_setts
from promit_search.func.enable_key_pharms.lib.find_interactions import find_interactions
from promit_search.io import gen

from display_interaction import write_interaction_pymol_script

LOCAL_DIR = Path(os.path.dirname(__file__))
INPUT_DIR = (LOCAL_DIR / ".." /  ".." / "tests" / "input").resolve()
PROT_FILE: Path = (INPUT_DIR / "prot.pdb").resolve()
SDF_DIR: Path = (INPUT_DIR / "find_pharms_op").resolve()


def test(input_dir, output_dir):
    # will take in an SDF + json file, show which atoms are doing which interactions, and which
    # pharmacophores were present initially, and which are present after
    # run main
    main(input_dir, PROT_FILE, output_dir)
    # for each sdf, find interactions
    prolif_settings = setup_prolif_setts({})  
    for sdf_file in gen.find_files_rec(input_dir,["sdf"]):
        rdkit_prot = Chem.MolFromPDBFile(str(PROT_FILE), removeHs=False)
        protein_mol = plf.Molecule(rdkit_prot)
        result = find_interactions(sdf_file, 
            protein_mol, prolif_settings)
        op_file: Path = (output_dir / f"{sdf_file.stem}_init.pml").resolve()
        old_json_file: Path = (sdf_file.parent / f"{sdf_file.stem}.json").resolve()
        write_interaction_pymol_script(result, sdf_file, PROT_FILE, 
            op_file, 7, old_json_file, 0.5)
        op_file: Path = (output_dir / f"{sdf_file.stem}_final.pml").resolve()
        new_json_file: Path = (output_dir / f"{sdf_file.stem}.json").resolve()
        write_interaction_pymol_script(result, sdf_file, PROT_FILE, 
            op_file, 7, new_json_file, 0.5)


if __name__ == "__main__":
    input_dir = (INPUT_DIR / "find_pharms_op1" / "in").resolve()
    output_dir = (LOCAL_DIR / "output" / "test2").resolve()
    test(input_dir, output_dir)