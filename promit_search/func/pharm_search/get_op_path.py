from rdkit.Chem.BRICS import t
from loguru import logger
from pathlib import Path 


def get_op_path(op_dir: Path, input_parent: Path, input_path: Path, flatten: bool) -> tuple[Path, Path]:
    """Takes in an input path and the shared parent. It will then find the path
    to create that same relative path in output. If flatten is true, then it will
    just put file with same name in the root of output.

    Will take name of the input path, keep stem and return file path with .sdf
    and .csv

    Args:
        op_dir: the OP directory where all outputs are placed
        input_parent: the directory that holds all inputs
        input_path: the path trying to replicate in op_dir
        flatten: if placing it in root or following
            directory structure of input

    Returns:
        the input files new path in op_dir
    """
    sdf_name: str = "{}.sdf".format(input_path.stem)
    csv_name: str = "{}.csv".format(input_path.stem)

    if not flatten:
        diff: Path = input_path.relative_to(input_parent)
        return ((op_dir / diff.parent / sdf_name).resolve(),
            (op_dir / diff.parent / csv_name).resolve())
    else:
        return ((op_dir / sdf_name).resolve(),
            (op_dir / csv_name).resolve())