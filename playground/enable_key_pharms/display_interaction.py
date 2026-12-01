import json
from collections import defaultdict
from pathlib import Path

from loguru import logger

# interaction type (lowercase) -> PyMOL color
INTERACTION_COLORS: dict[str, str] = {
    "hydrophobic": "green",
    "hbdonor": "white",
    "hbacceptor": "yellow",
    "pistacking": "purple",
    "cationic": "blue",
    "anionic": "red",
}

# Pharmit pharmacophore feature name (lowercased) -> key in INTERACTION_COLORS.
# Pharmit names the same chemistry differently to ProLIF, so the names are
# mapped onto the existing color table rather than duplicating it.
PHARMACOPHORE_FEATURES: dict[str, str] = {
    "hydrophobic": "hydrophobic",
    "hydrogendonor": "hbdonor",
    "hydrogenacceptor": "hbacceptor",
    "aromatic": "pistacking",
    "positiveion": "cationic",
    "negativeion": "anionic",
}

MULTI_INTERACTION_COLOR = "cyan"
LIGAND_COLOR = "gray"
PHARM_TRANSPARENCY = 0.5


def _atom_selection(obj: str, indices: list[int]) -> str:
    """PyMOL selection for 0-based atom indices of an object.

    PyMOL's `rank` is the 0-based atom order in the loaded file, which matches
    RDKit/ProLIF indices when the SDF was read with removeHs=False.
    """
    ranks = " or ".join(f"rank {i}" for i in sorted(indices))
    return f"{obj} and ({ranks})"


def _read_pharmacophore_points(json_file: Path) -> list[dict]:
    """Returns the enabled points from a Pharmit-style pharmacophore JSON.

    Args:
        json_file: pharmacophore query JSON holding a top-level "points" list

    Warns:
        If the file has no usable "points" list

    Returns:
        The point dicts whose "enabled" key is true
    """
    data = json.loads(Path(json_file).read_text())
    points = data.get("points")
    if not isinstance(points, list):
        logger.warning(f"No 'points' list found in {json_file}")
        return []
    return [p for p in points if isinstance(p, dict) and p.get("enabled", False)]


def _pharmacophore_sphere_lines(
    json_file: Path,
    transparency: float = PHARM_TRANSPARENCY,
    group_name: str = "pharmacophore",
) -> list[str]:
    """PyMOL commands drawing a sphere for each enabled pharmacophore point.

    Each point becomes a pseudoatom at its x/y/z with its "radius" written to
    the atom's vdW radius, shown as a sphere. Points are grouped into one
    object per feature type so each can be toggled and colored on its own.

    Args:
        json_file: pharmacophore query JSON
        transparency: sphere transparency, 0.0 (opaque) to 1.0 (invisible)
        group_name: PyMOL group collecting the per-feature objects

    Warns:
        If a feature name is unmapped, or a point lacks usable coordinates

    Returns:
        PyMOL script lines, empty if nothing was drawable
    """
    points = _read_pharmacophore_points(json_file)
    if not points:
        return []

    # group points by the interaction key their feature name maps to
    by_feature: dict[str, list[tuple[float, float, float, float]]] = defaultdict(list)
    for point in points:
        raw_name = str(point.get("name", ""))
        key = PHARMACOPHORE_FEATURES.get(raw_name.lower())
        if key is None:
            logger.warning(
                f"No color assigned for pharmacophore feature '{raw_name}', skipping"
            )
            continue
        try:
            x = float(point["x"])
            y = float(point["y"])
            z = float(point["z"])
        except (KeyError, TypeError, ValueError):
            logger.warning(
                f"Pharmacophore point '{raw_name}' has no usable x/y/z, skipping"
            )
            continue
        radius = float(point.get("radius", 1.0))
        by_feature[key].append((x, y, z, radius))

    lines: list[str] = []
    objects: list[str] = []
    for key, pts in sorted(by_feature.items()):
        obj = f"pharm_{key}"
        objects.append(obj)
        for x, y, z, radius in pts:
            lines.append(
                f"pseudoatom {obj}, pos=[{x:.4f}, {y:.4f}, {z:.4f}], vdw={radius:.4f}"
            )
        lines.append(f"show spheres, {obj}")
        lines.append(f"color {INTERACTION_COLORS[key]}, {obj}")
        # per-object scale of 1.0 so the drawn radius is exactly `vdw`, whatever
        # global sphere_scale the interaction atoms set
        lines.append(f"set sphere_scale, 1.0, {obj}")
        lines.append(f"set sphere_transparency, {transparency}, {obj}")

    if objects:
        lines.append(f"group {group_name}, {' '.join(objects)}")
    return lines


def write_interaction_pymol_script(
    interactions: dict[str, list[int]],
    sdf_file: Path,
    pdb_file: Path,
    output_pml: Path,
    cutoff: float = 8.0,
    pharmacophore_json: Path | None = None,
    pharm_transparency: float = PHARM_TRANSPARENCY,
) -> Path:
    """Writes a PyMOL script that shows a ligand's interacting atoms by color.

    The ligand is shown as gray sticks. Each atom involved in an interaction is
    colored by interaction type, and atoms involved in more than one type are
    colored cyan. Protein residues with any atom within `cutoff` angstroms of
    the ligand are shown as sticks; the rest of the protein is a cartoon. If a
    pharmacophore JSON is given, every enabled point in it is also drawn as a
    transparent sphere colored by feature type.

    Args:
        interactions: interaction type -> list of 0-based ligand atom indices
        sdf_file: SDF holding the ligand (first molecule is used)
        pdb_file: PDB of the protein
        output_pml: where to write the PyMOL script
        cutoff: distance in angstroms defining the active site
        pharmacophore_json: optional pharmacophore query JSON to draw
        pharm_transparency: transparency of the pharmacophore spheres

    Warns:
        If an interaction type or pharmacophore feature has no assigned color,
        it is skipped

    Returns:
        Path to the written PyMOL script
    """
    # collect every interaction type each ligand atom takes part in
    atom_types: dict[int, set[str]] = defaultdict(set)
    for int_type, atoms in interactions.items():
        if int_type.lower() not in INTERACTION_COLORS:
            logger.warning(f"No color assigned for interaction '{int_type}', skipping")
            continue
        for atom in atoms:
            atom_types[int(atom)].add(int_type.lower())

    # group atoms by their final color
    atoms_by_color: dict[str, list[int]] = defaultdict(list)
    for atom, types in atom_types.items():
        if len(types) > 1:
            color = MULTI_INTERACTION_COLOR
        else:
            color = INTERACTION_COLORS[next(iter(types))]
        atoms_by_color[color].append(atom)

    protein_path = Path(pdb_file).resolve().as_posix()
    ligand_path = Path(sdf_file).resolve().as_posix()

    lines = [
        f'load "{protein_path}", protein',
        f'load "{ligand_path}", ligand',
        "hide everything",
        "show cartoon, protein",
        "color gray80, protein",
        # active site: whole residues with any atom within the cutoff of the ligand
        f"select active_site, byres (protein within {cutoff} of ligand)",
        "show sticks, active_site",
        "util.cbao active_site",  # orange carbons, so they don't clash with green
        "hide sticks, active_site and hydro and (neighbor elem C)",  # nonpolar H
        "show sticks, ligand",
        f"color {LIGAND_COLOR}, ligand",
    ]

    for color, atoms in sorted(atoms_by_color.items()):
        sel_name = f"inter_{color}"
        lines.append(f"select {sel_name}, {_atom_selection('ligand', atoms)}")
        lines.append(f"color {color}, {sel_name}")
        lines.append(f"show spheres, {sel_name}")

    lines.append("set sphere_scale, 0.25")

    if pharmacophore_json is not None:
        lines += _pharmacophore_sphere_lines(
            pharmacophore_json, transparency=pharm_transparency
        )

    lines += [
        "deselect",
        "orient ligand",
        f"zoom active_site, 2",
    ]

    output_pml = Path(output_pml)
    output_pml.parent.mkdir(parents=True, exist_ok=True)
    output_pml.write_text("\n".join(lines) + "\n")
    return output_pml


def write_pharmacophore_pymol_script(
    pharmacophore_json: Path,
    output_pml: Path,
    pdb_file: Path | None = None,
    sdf_file: Path | None = None,
    transparency: float = PHARM_TRANSPARENCY,
) -> Path:
    """Writes a PyMOL script showing only a pharmacophore's spheres.

    Every enabled point in the query becomes a transparent sphere centered on
    its x/y/z with its "radius", colored by feature type. A protein and ligand
    can optionally be loaded alongside for context.

    Args:
        pharmacophore_json: pharmacophore query JSON
        output_pml: where to write the PyMOL script
        pdb_file: optional protein PDB to show as a cartoon
        sdf_file: optional ligand SDF to show as sticks
        transparency: sphere transparency, 0.0 (opaque) to 1.0 (invisible)

    Returns:
        Path to the written PyMOL script
    """
    lines: list[str] = []

    if pdb_file is not None:
        lines.append(f'load "{Path(pdb_file).resolve().as_posix()}", protein')
    if sdf_file is not None:
        lines.append(f'load "{Path(sdf_file).resolve().as_posix()}", ligand')

    lines.append("hide everything")
    if pdb_file is not None:
        lines += ["show cartoon, protein", "color gray80, protein"]
    if sdf_file is not None:
        lines += ["show sticks, ligand", f"color {LIGAND_COLOR}, ligand"]

    lines += _pharmacophore_sphere_lines(pharmacophore_json, transparency=transparency)
    lines += ["deselect", "zoom pharmacophore, 3"]

    output_pml = Path(output_pml)
    output_pml.parent.mkdir(parents=True, exist_ok=True)
    output_pml.write_text("\n".join(lines) + "\n")
    return output_pml