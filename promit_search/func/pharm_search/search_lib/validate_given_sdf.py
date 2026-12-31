
"""Validates if user gave SDF and if it is valid. Returns helpful errors.
"""

from pathlib import Path 
from loguru import logger

import warnings
with warnings.catch_warnings(record=True):
    from rdkit import Chem
    from rdkit.Chem.rdmolfiles import SDMolSupplier

from promit_search.io import sdf
from promit_search.io import gen


def validate_given_sdf(temp_folder: Path) -> tuple[Chem.SDMolSupplier | None, Path]:
    """Will check temp folder for SDF and validate it.
    Return what is wrong with it, if invalid

    Args:
        temp_folder: folder where SDF should be found

    Returns:
        if valid, returns RDKit iterator. If invalid, returns None
        The path of the molecules SDF
    """

    # get all SDFs
    path_list: list[Path] = gen.find_files_rec(temp_folder, ["sdf"])
    logger.info("{} SDFs found".format(len(path_list)))
    # check count
    if len(path_list) == 0:
        logger.warning("No valid SDF found. Make sure it is in {} and has .sdf ending.".format(temp_folder))
        return (None, Path())
    if len(path_list) > 1:
        logger.warning("Too many SDFs in folder. Should only be 1. Check {} and make sure only \
            the just downloaded sdf is present.".format(temp_folder))
        return (None, Path())
    # check overall valid
    try:
        sdf_list: SDMolSupplier = sdf.validate(path_list[0])
        logger.info("{} successfully loaded.".format(path_list[0].name))
        return (sdf_list, path_list[0])
    except:
        return (None, Path())