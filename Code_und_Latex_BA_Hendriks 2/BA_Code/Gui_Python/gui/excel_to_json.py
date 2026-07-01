#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook


EXCLUDE_SURFACE_RULES = [
    {"column": "Name", "values": ["ThreadedHoleM10x14", "FlangeSurfaceConnected"]},
    {"column": "Name", "values": ["clamping surface steel A", "ClampingSurfaceSteelB"]},
    {"column": "10_MaterialName", "values": ["Air", "Luft", "oil"]},
    {
        "all": [
            {"column": "Name", "values": ["FlangeSurfaceConnected"]},
            {"column": "Diameter", "values": ["80", "80.0", "80,0"]},
        ]
    },
]

NUMERIC_COLUMNS = [
    "Diameter",
    "diameter",
    "Length",
    "A",
    "B",
    "11_x",
    "12_y",
    "13_z",
    "11_x_-tolerance",
    "11_x_+tolerance",
    "12_y_-tolerance",
    "12_y_+tolerance",
    "13_z_-tolerance",
    "13_z_+tolerance",
    "alpha",
    "beta",
    "gamma",
]

SIZE_COLUMNS = ["Diameter", "diameter", "Length", "A", "B"]

TOLERANCE_COLUMNS = [
    "11_x_-tolerance",
    "11_x_+tolerance",
    "12_y_-tolerance",
    "12_y_+tolerance",
    "13_z_-tolerance",
    "13_z_+tolerance",
]

SHIFT_DEFINITIONS = [
    ("ORIGIN", None, 0.0, 0.0, 0.0),
    ("X_MINUS", "11_x_-tolerance", -1.0, 0.0, 0.0),
    ("X_PLUS", "11_x_+tolerance", 1.0, 0.0, 0.0),
    ("Y_MINUS", "12_y_-tolerance", 0.0, -1.0, 0.0),
    ("Y_PLUS", "12_y_+tolerance", 0.0, 1.0, 0.0),
    ("Z_MINUS", "13_z_-tolerance", 0.0, 0.0, -1.0),
    ("Z_PLUS", "13_z_+tolerance", 0.0, 0.0, 1.0),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Erzeugt ME-data.json aus der Wirkflaechen-Excel.")
    parser.add_argument("--excel", required=True, help="Pfad zur Excel-Datei.")
    parser.add_argument("--output", default="data.json", help="Zielpfad fuer die JSON-Datei.")
    parser.add_argument("--sheet", default="Ausgangsdaten_Korrigiert", help="Sheet mit den Wirkflaechen.")
    parser.add_argument("--material-column", default="", help="Materialoptionsspalte, z.B. 10_MaterialList_Shorter.")
    parser.add_argument("--solver-config", default="", help="Optionale SolverConfig-JSON, die in data.json eingebettet wird.")
    parser.add_argument("--cluster-count", type=int, default=0, help="Optional feste Clusteranzahl.")
    parser.add_argument("--min-wfs-per-cluster", type=int, default=2, help="Fallback fuer automatische Clusteranzahl.")
    parser.add_argument("--keep-excluded", action="store_true", help="Ausschlussfilter deaktivieren.")
    return parser.parse_args()


def normalize_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for column in NUMERIC_COLUMNS:
        if column not in df.columns:
            continue
        values = df[column].astype(str).str.replace(",", ".", regex=False).str.strip()
        values = values.mask(values.isin(["", "nan", "None"]))
        df[column] = pd.to_numeric(values, errors="coerce")
    return df


def scale_size_columns_to_mm(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for column in SIZE_COLUMNS:
        if column in df.columns:
            df[column] = df[column] * 1000.0
    return df


def excel_fill_key(cell) -> str:
    fill = cell.fill
    if fill is None or fill.fill_type is None:
        return ""
    color = fill.fgColor
    if color is None:
        return ""
    if color.type == "rgb":
        value = str(color.rgb or "").upper()
        return "" if value in {"", "00000000", "FFFFFFFF"} else value
    if color.type == "indexed":
        return "" if color.indexed in (None, 9, 64) else f"indexed:{color.indexed}"
    if color.type == "theme":
        return f"theme:{color.theme}:{round(float(color.tint or 0.0), 6)}"
    return str(color.type)


def excel_value_key(value) -> str:
    if value is None:
        return ""
    try:
        return f"{float(str(value).replace(',', '.')):.6f}"
    except Exception:
        return str(value).strip()


def read_shift_color_groups(excel_path: Path, sheet_name: str) -> dict[int, dict]:
    workbook = load_workbook(excel_path, data_only=True)
    if sheet_name not in workbook.sheetnames:
        return {}
    worksheet = workbook[sheet_name]
    headers = {str(cell.value).strip(): cell.column for cell in worksheet[1] if cell.value is not None}
    tolerance_columns = [headers[column] for column in TOLERANCE_COLUMNS if column in headers]
    if not tolerance_columns:
        return {}

    first_seen: dict[tuple[str, ...], int] = {}
    signatures_by_excel_index: dict[int, tuple[str, ...]] = {}
    for excel_index in range(worksheet.max_row - 1):
        row_number = excel_index + 2
        signature = tuple(
            (
                f"{excel_fill_key(worksheet.cell(row_number, column))}:"
                f"{excel_value_key(worksheet.cell(row_number, column).value)}"
            )
            if excel_fill_key(worksheet.cell(row_number, column))
            else ""
            for column in tolerance_columns
        )
        if not any(signature):
            continue
        signatures_by_excel_index[excel_index] = signature
        first_seen.setdefault(signature, excel_index)

    ordered_signatures = sorted(first_seen, key=lambda signature: first_seen[signature])
    group_id_by_signature = {
        signature: f"SHIFT_{index + 1:03d}" for index, signature in enumerate(ordered_signatures)
    }
    return {
        excel_index: {
            "shiftGroupId": group_id_by_signature[signature],
            "shiftColorSignature": "|".join(signature),
        }
        for excel_index, signature in signatures_by_excel_index.items()
    }


def attach_shift_groups(df: pd.DataFrame, excel_path: Path, sheet_name: str) -> pd.DataFrame:
    df = df.copy()
    shift_groups = read_shift_color_groups(excel_path, sheet_name)
    df["shiftGroupId"] = df["__excelIndex"].map(
        lambda excel_index: shift_groups.get(int(excel_index), {}).get("shiftGroupId")
    )
    return df


def build_exclusion_mask(df: pd.DataFrame) -> pd.Series:
    mask = pd.Series(False, index=df.index)
    for rule in EXCLUDE_SURFACE_RULES:
        if "all" in rule:
            rule_mask = pd.Series(True, index=df.index)
            for sub_rule in rule["all"]:
                column = sub_rule.get("column")
                values = [str(value).strip() for value in sub_rule.get("values", [])]
                if not column or column not in df.columns or not values:
                    rule_mask &= False
                else:
                    rule_mask &= df[column].fillna("").astype(str).str.strip().isin(values)
            mask |= rule_mask
            continue
        column = rule.get("column")
        values = [str(value).strip() for value in rule.get("values", [])]
        if column and column in df.columns and values:
            mask |= df[column].fillna("").astype(str).str.strip().isin(values)
    return mask


def choose_material_column(df: pd.DataFrame, configured: str) -> str:
    if configured:
        if configured not in df.columns:
            raise RuntimeError(f"Materialspalte fehlt: {configured}")
        return configured
    for column in ["10_MaterialList", "10_MaterialList_Maximal", "10_MaterialList_Shorter"]:
        if column in df.columns:
            return column
    if "10_MaterialName" in df.columns:
        return "10_MaterialName"
    raise RuntimeError("Keine Materialspalte gefunden.")


def attach_material_options_column(df: pd.DataFrame, material_column: str) -> pd.DataFrame:
    df = df.copy()
    df["10_MaterialList"] = df[material_column]
    return df


def material_name(row: pd.Series) -> str:
    text = str(row.get("10_MaterialName", "")).strip()
    return text if text and text.lower() != "nan" else "Unbekannt"


def material_options(row: pd.Series) -> list[str]:
    raw = row.get("10_MaterialList")
    options: list[str] = []
    if raw is not None and not pd.isna(raw):
        for part in str(raw).split(";"):
            name = part.strip()
            if name and name not in options:
                options.append(name)
    return options if options else [material_name(row)]


def value(row: pd.Series, column: str) -> float | None:
    raw = row.get(column)
    if raw is None or pd.isna(raw):
        return None
    return float(raw)


def numeric_value(row: pd.Series, column: str, default: float = 0.0) -> float:
    raw = row.get(column)
    if raw is None or pd.isna(raw):
        return default
    return float(raw)


def rotation_matrix(alpha: float = 0.0, beta: float = 0.0, gamma: float = 0.0) -> np.ndarray:
    rx = np.array([
        [1.0, 0.0, 0.0],
        [0.0, math.cos(alpha), -math.sin(alpha)],
        [0.0, math.sin(alpha), math.cos(alpha)],
    ])
    ry = np.array([
        [math.cos(beta), 0.0, math.sin(beta)],
        [0.0, 1.0, 0.0],
        [-math.sin(beta), 0.0, math.cos(beta)],
    ])
    rz = np.array([
        [math.cos(gamma), -math.sin(gamma), 0.0],
        [math.sin(gamma), math.cos(gamma), 0.0],
        [0.0, 0.0, 1.0],
    ])
    return rz @ ry @ rx


def transform_points(points: np.ndarray, center: np.ndarray, rotation: np.ndarray) -> np.ndarray:
    return points @ rotation.T + center


def rect_size(row: pd.Series) -> tuple[float, float]:
    a = value(row, "A")
    b = value(row, "B")
    if a is None:
        a = numeric_value(row, "Diameter")
    if b is None:
        b = numeric_value(row, "diameter")
    return a, b


def surface_extent_points(row: pd.Series) -> np.ndarray:
    x = value(row, "11_x")
    y = value(row, "12_y")
    z = value(row, "13_z")
    if x is None or y is None or z is None:
        return np.empty((0, 3))

    center = np.array([x, y, z], dtype=float)
    rotation = rotation_matrix(
        numeric_value(row, "alpha"),
        numeric_value(row, "beta"),
        numeric_value(row, "gamma"),
    )
    surface_type = str(row.get("Type_norm", row.get("Type", ""))).lower().strip()

    if surface_type in {"circle", "ring"}:
        radius = numeric_value(row, "Diameter") / 2.0
        t = np.linspace(0.0, 2.0 * math.pi, 120)
        local = np.column_stack([radius * np.cos(t), radius * np.sin(t), np.zeros_like(t)])
        return transform_points(local, center, rotation)

    if surface_type == "rect":
        a, b = rect_size(row)
        local = np.array([
            [-a / 2.0, -b / 2.0, 0.0],
            [a / 2.0, -b / 2.0, 0.0],
            [a / 2.0, b / 2.0, 0.0],
            [-a / 2.0, b / 2.0, 0.0],
        ])
        return transform_points(local, center, rotation)

    if surface_type == "latcyl":
        radius = numeric_value(row, "Diameter") / 2.0
        length = numeric_value(row, "Length")
        t = np.linspace(0.0, 2.0 * math.pi, 80)
        circle1 = np.column_stack([radius * np.cos(t), radius * np.sin(t), np.zeros_like(t)])
        circle2 = np.column_stack([radius * np.cos(t), radius * np.sin(t), np.full_like(t, length)])
        return transform_points(np.vstack([circle1, circle2]), center, rotation)

    return np.array([center], dtype=float)


def surface_offsets(row: pd.Series) -> tuple[np.ndarray, np.ndarray, str]:
    x = value(row, "11_x")
    y = value(row, "12_y")
    z = value(row, "13_z")
    if x is None or y is None or z is None:
        return np.zeros(3), np.zeros(3), "pointFallback"

    center = np.array([x, y, z], dtype=float)
    points = surface_extent_points(row)
    if points.size == 0:
        return np.zeros(3), np.zeros(3), "pointFallback"
    return points.min(axis=0) - center, points.max(axis=0) - center, "geometry"


def add_surface_bounds(position: dict, min_offset: np.ndarray, max_offset: np.ndarray, source: str) -> dict:
    enriched = dict(position)
    center = np.array([position["x"], position["y"], position["z"]], dtype=float)
    surface_min = center + min_offset
    surface_max = center + max_offset
    enriched.update({
        "surfaceMinX": float(surface_min[0]),
        "surfaceMinY": float(surface_min[1]),
        "surfaceMinZ": float(surface_min[2]),
        "surfaceMaxX": float(surface_max[0]),
        "surfaceMaxY": float(surface_max[1]),
        "surfaceMaxZ": float(surface_max[2]),
        "surfaceBoundsSource": source,
    })
    return enriched


def positions_from_tolerances(row: pd.Series) -> list[dict]:
    x = value(row, "11_x")
    y = value(row, "12_y")
    z = value(row, "13_z")
    if x is None or y is None or z is None:
        return []

    positions = [{
        "x": x,
        "y": y,
        "z": z,
        "shiftKey": "ORIGIN",
        "dx": 0.0,
        "dy": 0.0,
        "dz": 0.0,
    }]
    for shift_key, column, direction_x, direction_y, direction_z in SHIFT_DEFINITIONS[1:]:
        tolerance = value(row, column)
        if tolerance is None or abs(tolerance) < 1e-12:
            continue
        dx = direction_x * tolerance
        dy = direction_y * tolerance
        dz = direction_z * tolerance
        positions.append({
            "x": x + dx,
            "y": y + dy,
            "z": z + dz,
            "shiftKey": shift_key,
            "dx": dx,
            "dy": dy,
            "dz": dz,
        })

    unique = []
    seen = set()
    for position in positions:
        key = (
            position["shiftKey"],
            round(position["x"], 6),
            round(position["y"], 6),
            round(position["z"], 6),
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append(position)

    min_offset, max_offset, source = surface_offsets(row)
    return [add_surface_bounds(position, min_offset, max_offset, source) for position in unique]


def read_matrix_sheet(excel_path: Path, sheet_name: str) -> pd.DataFrame:
    try:
        return pd.read_excel(excel_path, sheet_name=sheet_name, dtype=str)
    except Exception:
        return pd.DataFrame()


def matrix_value(df: pd.DataFrame, row_index: int, column_index: int) -> str:
    if row_index >= len(df.index) or column_index >= len(df.columns):
        return ""
    raw = df.iat[row_index, column_index]
    if raw is None or pd.isna(raw):
        return ""
    return str(raw).strip()


def build_pair_relations(excel_path: Path, surface_df: pd.DataFrame) -> list[dict]:
    must_link = read_matrix_sheet(excel_path, "MustLink")
    modul_matrix = read_matrix_sheet(excel_path, "Modulmatrix")
    wf_pair_matrix = read_matrix_sheet(excel_path, "Wirkflaechenpaarmatrix")

    pair_relations: dict[tuple[int, int], str] = {}
    excel_indices = [int(index) for index in surface_df["__excelIndex"].tolist()]
    for first_active_index, first_excel_index in enumerate(excel_indices):
        for second_active_index in range(first_active_index + 1, len(excel_indices)):
            second_excel_index = excel_indices[second_active_index]
            must_link_value = matrix_value(must_link, first_excel_index, second_excel_index)
            modul_value = matrix_value(modul_matrix, first_excel_index, second_excel_index)
            wf_pair_value = matrix_value(wf_pair_matrix, first_excel_index, second_excel_index)
            wf_pair_reverse_value = matrix_value(wf_pair_matrix, second_excel_index, first_excel_index)

            if must_link_value == "1":
                relation = "MUST_LINK"
            elif modul_value == "0" or wf_pair_value == "0" or wf_pair_reverse_value == "0":
                relation = "CANNOT_LINK"
            else:
                continue
            pair_relations[(first_active_index, second_active_index)] = relation

    return [
        {"first": first, "second": second, "relation": relation}
        for (first, second), relation in sorted(pair_relations.items())
    ]


def read_surface_data(excel_path: Path, sheet_name: str, material_column: str, keep_excluded: bool) -> pd.DataFrame:
    df = pd.read_excel(excel_path, sheet_name=sheet_name, dtype=str)
    df.columns = [str(column).strip() for column in df.columns]
    df["__excelIndex"] = range(len(df))
    df = normalize_numeric_columns(df)
    df = scale_size_columns_to_mm(df)
    df = attach_material_options_column(df, choose_material_column(df, material_column))
    df = attach_shift_groups(df, excel_path, sheet_name)

    if not keep_excluded:
        df = df.loc[~build_exclusion_mask(df)].reset_index(drop=True).copy()

    valid_coords = df[["11_x", "12_y", "13_z"]].notna().all(axis=1)
    df = df.loc[valid_coords].reset_index(drop=True).copy()
    df["Element_ID"] = [f"WF_{index + 1}" for index in range(len(df))]
    return df


def read_solver_config(path_text: str, min_wfs_per_cluster: int) -> dict:
    if path_text:
        path = Path(path_text).expanduser().resolve()
        payload = json.loads(path.read_text(encoding="utf-8"))
        return payload if isinstance(payload, dict) else {}
    return {"minWfsPerCluster": min_wfs_per_cluster}


def build_model_data(surface_df: pd.DataFrame, pair_relations: list[dict],
        solver_config: dict, cluster_count: int) -> dict:
    materials = sorted({material for _, row in surface_df.iterrows() for material in material_options(row)})
    wf_list = []
    for _, row in surface_df.iterrows():
        positions = positions_from_tolerances(row)
        if not positions:
            raise RuntimeError(f"Keine gueltige Position fuer {row.get('Element_ID')}")

        wf = {
            "name": str(row["Element_ID"]),
            "positions": positions,
            "possibleMaterials": material_options(row),
        }
        shift_group_id = row.get("shiftGroupId")
        if shift_group_id is not None and not pd.isna(shift_group_id) and str(shift_group_id).strip():
            wf["shiftGroupId"] = str(shift_group_id).strip()
        wf_list.append(wf)

    return {
        "anzahlCluster": cluster_count,
        "anzahlMaterialien": len(materials),
        "materialNames": materials,
        "wfList": wf_list,
        "pairRelations": pair_relations,
        "solverConfig": solver_config,
    }


def main() -> int:
    args = parse_args()
    excel_path = Path(args.excel).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()
    if not excel_path.exists():
        raise FileNotFoundError(excel_path)

    solver_config = read_solver_config(args.solver_config, args.min_wfs_per_cluster)
    surface_df = read_surface_data(excel_path, args.sheet, args.material_column, args.keep_excluded)
    pair_relations = build_pair_relations(excel_path, surface_df)
    cluster_count = args.cluster_count or math.ceil(len(surface_df) / max(1, int(args.min_wfs_per_cluster)))
    model_data = build_model_data(surface_df, pair_relations, solver_config, cluster_count)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(model_data, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"JSON geschrieben: {output_path}")
    print(f"WF: {len(model_data['wfList'])}")
    print(f"Materialien: {len(model_data['materialNames'])}")
    print(f"Cluster: {model_data['anzahlCluster']}")
    print(f"Pair-Regeln: {len(model_data['pairRelations'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
