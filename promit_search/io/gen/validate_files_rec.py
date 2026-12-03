from MDAnalysis.topology.LAMMPSParser import val

from pathlib import Path
from .find_files_rec import find_files_rec
from .dir_verify import dir_verify

from loguru import logger

def get_validate_recursive(input_dir: Path, file_type: str, validate, valid_kwarg = {},
                           min: int = 1) -> list[Path]:
    """Takes in a directory to recursively search. Will then 
    validate each result and only return ones that pass

    Args:
        input_dir: directory searched for file type
        file_type: the file type searched for
        validate: function to validate file typ
        valid_kwarg: parameters passed into validate function
        min: minimum numer of files to reutnr

    Returns:
        list of validated file types
    
    Exception:
        If found files is less then minimum
    """
    dir_verify(input_dir, False)
    files: list[Path] = find_files_rec(input_dir, [file_type])
    validate_files: list[Path] = []
    for file in files:
        try:
            validate(file, **valid_kwarg)
            validate_files.append(file)
        except:
            logger.warning("{} file {} is invalid. Skipping.".format(file_type, file))
    if len(validate_files) < min:
        raise Exception("Only found {} {} files in {}".format(
            len(validate_files), file_type, input_dir))
    return validate_files