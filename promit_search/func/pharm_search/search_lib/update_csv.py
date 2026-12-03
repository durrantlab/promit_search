from pathlib import Path


def update_csv(pharm_sdf_op: Path, csv_file: Path, max_num: int) -> int:
    """Updates CSV based on the pharmit search

    Args:
        pharm_sdf_op: where the pharmit search op is
        csv_file: where the csv file is
        max_num: max number of molecules to return
    """
    # open up files
    file_name: str = pharm_csv_op.stem
    with open(pharm_csv_op, "r") as f:
        csv_pharm: list[list[str]] = [
            [item2 for item2 in item.strip().split(",")]
            for item in f.read().strip().split("\n")
        ][1:]
    with open(csv_file, "r") as f:
        csv_final: list[list[str]] = [
            [item2 for item2 in item.strip().split(",")]
            for item in f.read().strip().split("\n")
        ]
    # calculate number of total molecules
    mol_num = int(csv_final[0][0])
    # add each molecule, if not already inside
    for mol in csv_pharm:
        name: str = mol[0]
        rmsd: str = mol[1]
        if not _already_inside_csv(csv_final, name):
            csv_final.append(["0", name, str(rmsd), file_name])
            mol_num = mol_num + 1
        if mol_num == max_num:
            break
    csv_final[0][0] = str(mol_num)
    # write out csv
    with open(csv_file, "w") as f:
        text: str = "\n".join([",".join(item) for item in csv_final])
        f.write(text)
    return mol_num



def _already_inside_csv(csv: list[list[str]], name: str) -> bool:
    for line in csv[1:]:
        if line[1] == name:
            return True
    return False
