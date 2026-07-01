#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
PLOTLY_DIR = ROOT / "Gui_Python" / "Plotly_Visualisierung"
EXCEL_PATH = ROOT / "Gui_Python" / "Datensatz" / "00_ListeUndMatrizenKorrigiert_langLang_mitToleranzen_v2.xlsx"
OUTPUT_DIR = ROOT / "Output"
SOLUTION_PATH = OUTPUT_DIR / "solution.json"
VISUALIZATION_DIR = OUTPUT_DIR / "Visualisierung"

NUMERIC_COLUMNS = [
    "Diameter",
    "diameter",
    "Length",
    "A",
    "B",
    "11_x",
    "12_y",
    "13_z",
    "alpha",
    "beta",
    "gamma",
]

SIZE_COLUMNS = ["Diameter", "diameter", "Length", "A", "B"]

EXCLUDE_RULES = [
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

COLORS = [
    "#1f77b4",
    "#aec7e8",
    "#ff7f0e",
    "#ffbb78",
    "#2ca02c",
    "#98df8a",
    "#d62728",
    "#ff9896",
    "#9467bd",
    "#c5b0d5",
    "#8c564b",
    "#e377c2",
    "#f7b6d2",
    "#7f7f7f",
    "#c7c7c7",
    "#bcbd22",
    "#dbdb8d",
    "#17becf",
    "#9edae5",
]


def main() -> int:
    pruefe_eingaben()
    sys.path.insert(0, str(PLOTLY_DIR))
    from lib99_plotly_saver import save_plotly_outputs

    solution = read_json(SOLUTION_PATH)
    surface_df, excluded_df = read_surfaces()
    surface_df = apply_solution_positions(surface_df, solution)
    clusters = build_clusters(solution)
    if not clusters:
        print("Keine Cluster in solution.json gefunden.")
        return 1

    plot_dir = save_plotly_outputs(
        surface_df,
        clusters,
        simple_hierarchy(list(clusters.keys())),
        excluded_surface_df=excluded_df,
        base_dir=VISUALIZATION_DIR,
        suffix="",
    )
    html_path = plot_dir / "cluster_3d.html"
    add_bounding_boxes(html_path, solution)
    print(f"HTML: {html_path}")
    return 0


def pruefe_eingaben() -> None:
    missing = [path for path in [EXCEL_PATH, SOLUTION_PATH, PLOTLY_DIR / "lib99_plotly_saver.py"] if not path.exists()]
    if missing:
        print("Fehlende Dateien:")
        for path in missing:
            print(f"  {path}")
        raise SystemExit(1)


def read_json(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload if isinstance(payload, dict) else {}


def read_surfaces() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_excel(EXCEL_PATH, sheet_name="Ausgangsdaten_Korrigiert", dtype=str)
    df.columns = [str(column).strip() for column in df.columns]
    df = normalize_numeric_columns(df)
    df = scale_size_columns(df)
    if "Type" in df.columns:
        df["Type_norm"] = df["Type"].fillna("").astype(str).str.lower().str.strip()

    excluded_mask = build_exclusion_mask(df, EXCLUDE_RULES)
    excluded_df = df.loc[excluded_mask].reset_index(drop=True).copy()
    surface_df = df.loc[~excluded_mask].reset_index(drop=True).copy()
    valid_coords = surface_df[["11_x", "12_y", "13_z"]].notna().all(axis=1)
    if not bool(valid_coords.all()):
        excluded_df = pd.concat([excluded_df, surface_df.loc[~valid_coords]], ignore_index=True)
        surface_df = surface_df.loc[valid_coords].reset_index(drop=True)

    surface_df["Element_ID"] = [f"WF_{index + 1}" for index in range(len(surface_df))]
    if not excluded_df.empty:
        excluded_df["Element_ID"] = [f"EX_{index + 1}" for index in range(len(excluded_df))]
    return surface_df, excluded_df


def normalize_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for column in NUMERIC_COLUMNS:
        if column not in df.columns:
            continue
        values = df[column].astype(str).str.replace(",", ".", regex=False).str.strip()
        values = values.mask(values.isin(["", "nan", "None"]))
        df[column] = pd.to_numeric(values, errors="coerce")
    return df


def scale_size_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for column in SIZE_COLUMNS:
        if column in df.columns:
            df[column] = df[column] * 1000.0
    return df


def build_exclusion_mask(df: pd.DataFrame, rules: list[dict]) -> pd.Series:
    mask = pd.Series(False, index=df.index)
    for rule in rules:
        if "all" in rule:
            rule_mask = pd.Series(True, index=df.index)
            for sub_rule in rule["all"]:
                rule_mask &= build_exclusion_mask(df, [sub_rule])
            mask |= rule_mask
            continue

        column = rule.get("column")
        values = [str(value).strip() for value in rule.get("values", [])]
        if not column or column not in df.columns or not values:
            continue
        series = df[column].fillna("").astype(str).str.strip()
        mask |= series.isin(values)
    return mask


def apply_solution_positions(surface_df: pd.DataFrame, solution: dict) -> pd.DataFrame:
    shifted = surface_df.copy()
    for assignment in solution.get("assignments", []) or []:
        wf_index = assignment.get("wfIndex")
        point = assignment.get("point") or []
        if wf_index is None or len(point) != 3:
            continue
        index = int(wf_index)
        if index < 0 or index >= len(shifted.index):
            continue
        shifted.at[index, "11_x"] = float(point[0])
        shifted.at[index, "12_y"] = float(point[1])
        shifted.at[index, "13_z"] = float(point[2])
        material = str(assignment.get("materialId", "")).strip()
        if material:
            shifted.at[index, "10_MaterialName"] = material
    return shifted


def build_clusters(solution: dict) -> dict[str, list[str]]:
    clusters: dict[int, list[str]] = {}
    for assignment in solution.get("assignments", []) or []:
        wf_index = assignment.get("wfIndex")
        cluster_id = assignment.get("clusterId")
        if wf_index is None or cluster_id is None:
            continue
        clusters.setdefault(int(cluster_id), []).append(f"WF_{int(wf_index) + 1}")
    return {f"Cluster {cluster_id}": labels for cluster_id, labels in sorted(clusters.items())}


def simple_hierarchy(labels: list[str]) -> dict:
    return {
        "children": {},
        "heights": {str(label): 0.0 for label in labels},
        "roots": [str(label) for label in labels],
        "steps": {},
    }


def add_bounding_boxes(html_path: Path, solution: dict) -> None:
    traces = []
    for index, cluster in enumerate(solution.get("clusters", []) or []):
        trace = bounding_box_trace(cluster, index)
        if trace:
            traces.append(trace)
    if not traces or not html_path.exists():
        return

    content = html_path.read_text(encoding="utf-8")
    marker = "const traces = "
    start = content.find(marker)
    if start < 0:
        return
    json_start = start + len(marker)
    json_end = content.find(";\n    const layout", json_start)
    if json_end < 0:
        return
    current = json.loads(content[json_start:json_end])
    current.extend(traces)
    html_path.write_text(content[:json_start] + json.dumps(current) + content[json_end:], encoding="utf-8")


def bounding_box_trace(cluster: dict, cluster_index: int) -> dict | None:
    bounds = []
    for position in cluster.get("positionsByWf", []) or []:
        surface_min = position.get("surfaceMin") or []
        surface_max = position.get("surfaceMax") or []
        if len(surface_min) == 3 and len(surface_max) == 3:
            bounds.append(([float(value) for value in surface_min], [float(value) for value in surface_max]))
            continue
        point = position.get("point") or []
        if len(point) == 3:
            fallback = [float(value) for value in point]
            bounds.append((fallback, fallback))
    if not bounds:
        return None

    mins = [min(surface_min[axis] for surface_min, _ in bounds) for axis in range(3)]
    maxs = [max(surface_max[axis] for _, surface_max in bounds) for axis in range(3)]
    extents = [maxs[axis] - mins[axis] for axis in range(3)]
    corners = [
        [mins[0], mins[1], mins[2]],
        [maxs[0], mins[1], mins[2]],
        [maxs[0], maxs[1], mins[2]],
        [mins[0], maxs[1], mins[2]],
        [mins[0], mins[1], maxs[2]],
        [maxs[0], mins[1], maxs[2]],
        [maxs[0], maxs[1], maxs[2]],
        [mins[0], maxs[1], maxs[2]],
    ]
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]
    x_values, y_values, z_values = [], [], []
    for start, end in edges:
        x_values.extend([corners[start][0], corners[end][0], None])
        y_values.extend([corners[start][1], corners[end][1], None])
        z_values.extend([corners[start][2], corners[end][2], None])

    cluster_id = cluster.get("clusterId", cluster_index)
    material = str(cluster.get("materialId", "")).strip() or "unbekannt"
    return {
        "type": "scatter3d",
        "mode": "lines+markers",
        "x": x_values,
        "y": y_values,
        "z": z_values,
        "name": f"BoundingBox Cluster {cluster_id}",
        "showlegend": True,
        "legendgroup": f"bbox-cluster-{cluster_id}",
        "line": {"color": COLORS[cluster_index % len(COLORS)], "width": 5, "dash": "dash"},
        "marker": {"color": COLORS[cluster_index % len(COLORS)], "size": 2},
        "hovertemplate": (
            f"BoundingBox Cluster {cluster_id}<br>"
            f"Material: {material}<br>"
            f"WF: {len(bounds)}<br>"
            f"dx={extents[0]:.3f} mm<br>"
            f"dy={extents[1]:.3f} mm<br>"
            f"dz={extents[2]:.3f} mm<br>"
            f"Summe={sum(extents):.3f} mm<extra></extra>"
        ),
    }


if __name__ == "__main__":
    sys.exit(main())
