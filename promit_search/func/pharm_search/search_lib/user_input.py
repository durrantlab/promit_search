
"""Prompts user to upload JSON and download SDF. Validates result. 
Also allows breaking from the manual search for this molecule.
"""


from pathlib import Path
from loguru import logger

import warnings
with warnings.catch_warnings(record=True):
    from rdkit import Chem

from .iter_pharm_old import iter_pharm
from .validate_given_sdf import validate_given_sdf



def user_input(iter_name: str, json_input: Path, temp_folder: Path,
    ) -> tuple[Chem.SDMolSupplier | None, Path]:
    """Once a JSON has been given to user, will wait for them to upload to pharmit
    and download the result. If valid, returns the molecules inside. Else, asks again.

    User can also break from this loop by typing "ESC"

    Args:
        iter_name: the name of the current iteration
        json_input: which JSON should be uploaded
        temp_folder: where final SDF should be placed

    Returns:
        The molecules returned from website or None if user breaks.
        The path of the molecules SDF
    """
   
    while True:
        mess: str = "Search #{} for {} put into {}. \
            Upload to pharmit server, search, and put hits into same folder. Then \
            Click enter here.".format(iter_name, json_input.name, temp_folder)
        print(mess)
        ret: str = input()
        # if return is escape, break
        if ret.lower() == "esc":
            logger.info("Broke out of manual pharmacophore search")
            return (None, Path())
        # validate input. Errors messages inside it.
        (moles, sdf_file) = validate_given_sdf(temp_folder)
        # if it is valid return it. Else loop continues
        if isinstance(moles, Chem.SDMolSupplier):
            return (moles, sdf_file)
