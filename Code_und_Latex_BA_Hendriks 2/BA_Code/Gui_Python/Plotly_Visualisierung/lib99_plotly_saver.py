"""
Plotly-Export fuer Cluster-Varianten.

Erzeugt pro Variante die interaktive 3D-HTML-Datei, das Dendrogramm und nutzt
zentrale Visual-Parameter fuer Linienbreiten und reproduzierbare Kamera-Presets.
Die HTML-Datei zeigt die aktuelle Kamera als JSON an, damit spaeter PNG-Exporte
mit derselben Perspektive erzeugt werden koennen.
"""

from datetime import datetime
import json
from pathlib import Path

import numpy as np
import pandas as pd


PLOTLY_CDN = "https://cdn.plot.ly/plotly-2.35.2.min.js"

# -----------------------------------------------------------------------------
# Visual-Parameter fuer reproduzierbare Vergleichsplots
# -----------------------------------------------------------------------------
#
# Plotly interpretiert Linienbreiten in Bildschirmpixeln. Diese Werte sind daher
# bewusst hoeher als bei Matplotlib gesetzt, damit die Kanten in HTML-Screenshots
# und spaeteren PNG-Exporten sichtbar bleiben.
SURFACE_LINE_WIDTH = 8
EXCLUDED_SURFACE_LINE_WIDTH = 4
CYLINDER_CONNECTOR_LINE_WIDTH_FACTOR = 0.65
MARKER_SIZE = 7
FILL_SURFACES = True
SURFACE_FILL_OPACITY = 0.18
EXCLUDED_SURFACE_FILL_OPACITY = 0.07
AXIS_FONT_SIZE = 12
AXIS_TITLE_STANDOFF = 48
DENDROGRAM_LINE_WIDTH = 3
DENDROGRAM_STEP_TEXT_SIZE = 12

# Vollstaendige Kamera-Presets: eye bestimmt die Blickrichtung, center den
# Zielpunkt, up die vertikale Bildachse. Orthographic vermeidet perspektivische
# Verkleinerung und ist fuer Vergleichsbilder meist stabiler als perspective.
CAMERA_PROJECTION_TYPE = "orthographic"
CAMERA_PRESETS = {
    "paper": {
        "eye": {
            "x": -5.181057,
            "y": 1.921135,
            "z": -5.467062,
        },
        "center": {
            "x": -0.583663,
            "y": -0.074448,
            "z": 0.409637,
        },
        "up": {
            "x": 0.151405,
            "y": 0.965998,
            "z": 0.209584,
        },
        "projection": {"type": CAMERA_PROJECTION_TYPE},
    },
    "iso": {
        "eye": {"x": 1.55, "y": 1.55, "z": 1.15},
        "center": {"x": 0.0, "y": 0.0, "z": 0.0},
        "up": {"x": 0.0, "y": 0.0, "z": 1.0},
        "projection": {"type": CAMERA_PROJECTION_TYPE},
    },
    "front": {
        "eye": {"x": 0.0, "y": 2.2, "z": 0.0},
        "center": {"x": 0.0, "y": 0.0, "z": 0.0},
        "up": {"x": 0.0, "y": 0.0, "z": 1.0},
        "projection": {"type": CAMERA_PROJECTION_TYPE},
    },
    "side": {
        "eye": {"x": 2.2, "y": 0.0, "z": 0.0},
        "center": {"x": 0.0, "y": 0.0, "z": 0.0},
        "up": {"x": 0.0, "y": 0.0, "z": 1.0},
        "projection": {"type": CAMERA_PROJECTION_TYPE},
    },
    "top": {
        "eye": {"x": 0.0, "y": 0.0, "z": 2.4},
        "center": {"x": 0.0, "y": 0.0, "z": 0.0},
        "up": {"x": 0.0, "y": 1.0, "z": 0.0},
        "projection": {"type": CAMERA_PROJECTION_TYPE},
    },
}
DEFAULT_CAMERA_PRESET = "paper"

CLUSTER_COLORS = [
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


def safe_value(value, default=0.0):
    """Warum: Diese Funktion trennt den Arbeitsschritt `safe value` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer safe value, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    if pd.isna(value):
        return default
    return float(value)


def rotation_matrix(alpha=0, beta=0, gamma=0):
    """Warum: Diese Funktion trennt den Arbeitsschritt `rotation matrix` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer rotation matrix, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    alpha = safe_value(alpha)
    beta = safe_value(beta)
    gamma = safe_value(gamma)

    rx = np.array([
        [1, 0, 0],
        [0, np.cos(alpha), -np.sin(alpha)],
        [0, np.sin(alpha), np.cos(alpha)],
    ])
    ry = np.array([
        [np.cos(beta), 0, np.sin(beta)],
        [0, 1, 0],
        [-np.sin(beta), 0, np.cos(beta)],
    ])
    rz = np.array([
        [np.cos(gamma), -np.sin(gamma), 0],
        [np.sin(gamma), np.cos(gamma), 0],
        [0, 0, 1],
    ])
    return rz @ ry @ rx


def transform_points(points, center, rotation):
    """Warum: Diese Funktion trennt den Arbeitsschritt `transform points` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer transform points, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    return points @ rotation.T + np.array(center)


def line_trace(points, name, color, width=3, showlegend=False, legendgroup=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `line trace` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer line trace, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    return {
        "type": "scatter3d",
        "mode": "lines",
        "x": points[:, 0].tolist(),
        "y": points[:, 1].tolist(),
        "z": points[:, 2].tolist(),
        "name": name,
        "showlegend": showlegend,
        "legendgroup": legendgroup or name,
        "line": {
            "color": color,
            "width": width,
        },
    }


def mesh_trace(points, triangles, name, color, opacity, showlegend=False, legendgroup=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `mesh trace` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer mesh trace, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    return {
        "type": "mesh3d",
        "x": points[:, 0].tolist(),
        "y": points[:, 1].tolist(),
        "z": points[:, 2].tolist(),
        "i": [triangle[0] for triangle in triangles],
        "j": [triangle[1] for triangle in triangles],
        "k": [triangle[2] for triangle in triangles],
        "name": name,
        "showlegend": showlegend,
        "legendgroup": legendgroup or name,
        "color": color,
        "opacity": opacity,
        "flatshading": True,
        "hoverinfo": "skip",
    }


def circle_points(center, radius, rotation, n=120):
    """Warum: Diese Funktion trennt den Arbeitsschritt `circle points` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer circle points, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    t = np.linspace(0, 2 * np.pi, n)
    local = np.column_stack([
        radius * np.cos(t),
        radius * np.sin(t),
        np.zeros_like(t),
    ])
    return transform_points(local, center, rotation)


def circle_fill_trace(center, radius, rotation, name, color, opacity, n=80, legendgroup=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `circle fill trace` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer circle fill trace, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    local = np.vstack([
        np.array([[0.0, 0.0, 0.0]]),
        np.column_stack([
            radius * np.cos(t),
            radius * np.sin(t),
            np.zeros_like(t),
        ]),
    ])
    points = transform_points(local, center, rotation)
    triangles = [
        (0, idx, 1 + (idx % n))
        for idx in range(1, n + 1)
    ]
    return mesh_trace(points, triangles, name, color, opacity, legendgroup=legendgroup)


def ring_fill_trace(center, r_outer, r_inner, rotation, name, color, opacity, n=96, legendgroup=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `ring fill trace` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer ring fill trace, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    outer = np.column_stack([
        r_outer * np.cos(t),
        r_outer * np.sin(t),
        np.zeros_like(t),
    ])
    inner = np.column_stack([
        r_inner * np.cos(t),
        r_inner * np.sin(t),
        np.zeros_like(t),
    ])
    points = transform_points(np.vstack([outer, inner]), center, rotation)
    triangles = []
    for idx in range(n):
        next_idx = (idx + 1) % n
        outer_a = idx
        outer_b = next_idx
        inner_a = n + idx
        inner_b = n + next_idx
        triangles.append((outer_a, outer_b, inner_a))
        triangles.append((outer_b, inner_b, inner_a))
    return mesh_trace(points, triangles, name, color, opacity, legendgroup=legendgroup)


def rectangle_points(center, a, b, rotation):
    """Warum: Diese Funktion trennt den Arbeitsschritt `rectangle points` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer rectangle points, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    local = np.array([
        [-a / 2, -b / 2, 0],
        [a / 2, -b / 2, 0],
        [a / 2, b / 2, 0],
        [-a / 2, b / 2, 0],
        [-a / 2, -b / 2, 0],
    ])
    return transform_points(local, center, rotation)


def rectangle_fill_trace(center, a, b, rotation, name, color, opacity, legendgroup=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `rectangle fill trace` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer rectangle fill trace, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    local = np.array([
        [-a / 2, -b / 2, 0],
        [a / 2, -b / 2, 0],
        [a / 2, b / 2, 0],
        [-a / 2, b / 2, 0],
    ])
    points = transform_points(local, center, rotation)
    return mesh_trace(points, [(0, 1, 2), (0, 2, 3)], name, color, opacity, legendgroup=legendgroup)


def cylinder_fill_trace(center, radius, length, rotation, name, color, opacity, n=80, legendgroup=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `cylinder fill trace` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer cylinder fill trace, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    circle1 = np.column_stack([
        radius * np.cos(t),
        radius * np.sin(t),
        np.zeros_like(t),
    ])
    circle2 = np.column_stack([
        radius * np.cos(t),
        radius * np.sin(t),
        np.full_like(t, length),
    ])
    points = transform_points(np.vstack([circle1, circle2]), center, rotation)
    triangles = []
    for idx in range(n):
        next_idx = (idx + 1) % n
        bottom_a = idx
        bottom_b = next_idx
        top_a = n + idx
        top_b = n + next_idx
        triangles.append((bottom_a, bottom_b, top_a))
        triangles.append((bottom_b, top_b, top_a))
    return mesh_trace(points, triangles, name, color, opacity, legendgroup=legendgroup)


def cylinder_traces(center, radius, length, rotation, name, color, width, showlegend, opacity, legendgroup=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `cylinder traces` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer cylinder traces, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    t = np.linspace(0, 2 * np.pi, 80)
    circle1 = np.column_stack([
        radius * np.cos(t),
        radius * np.sin(t),
        np.zeros_like(t),
    ])
    circle2 = np.column_stack([
        radius * np.cos(t),
        radius * np.sin(t),
        np.full_like(t, length),
    ])
    pts1 = transform_points(circle1, center, rotation)
    pts2 = transform_points(circle2, center, rotation)

    traces = []
    if FILL_SURFACES:
        traces.append(cylinder_fill_trace(center, radius, length, rotation, name, color, opacity, legendgroup=legendgroup))

    traces.extend([
        line_trace(pts1, name, color, width=width, showlegend=showlegend, legendgroup=legendgroup),
        line_trace(pts2, name, color, width=width, showlegend=False, legendgroup=legendgroup),
    ])
    for i in range(0, len(t), 10):
        segment = np.array([pts1[i], pts2[i]])
        traces.append(line_trace(
            segment,
            name,
            color,
            width=max(1, width * CYLINDER_CONNECTOR_LINE_WIDTH_FACTOR),
            showlegend=False,
            legendgroup=legendgroup,
        ))
    return traces


def get_rect_size(row):
    """Warum: Diese Funktion trennt den Arbeitsschritt `get rect size` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Gibt eine abgeleitete Information in kompakter Form zurueck.
    """
    a = row.get("A")
    b = row.get("B")
    if pd.isna(a):
        a = row.get("Diameter")
    if pd.isna(b):
        b = row.get("diameter")
    return a, b


def surface_traces(row, name, color, width=3, showlegend=False, fill_opacity=SURFACE_FILL_OPACITY, legendgroup=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `surface traces` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer surface traces, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    center = (row["11_x"], row["12_y"], row["13_z"])
    rotation = rotation_matrix(row.get("alpha"), row.get("beta"), row.get("gamma"))
    surface_type = str(row.get("Type_norm", row.get("Type", ""))).lower().strip()

    if surface_type == "circle":
        traces = []
        if FILL_SURFACES:
            traces.append(circle_fill_trace(center, row["Diameter"] / 2, rotation, name, color, fill_opacity, legendgroup=legendgroup))
        traces.append(line_trace(
            circle_points(center, row["Diameter"] / 2, rotation),
            name,
            color,
            width=width,
            showlegend=showlegend,
            legendgroup=legendgroup,
        ))
        return traces

    if surface_type == "ring":
        traces = []
        if FILL_SURFACES:
            traces.append(ring_fill_trace(
                center,
                row["Diameter"] / 2,
                row["diameter"] / 2,
                rotation,
                name,
                color,
                fill_opacity,
                legendgroup=legendgroup,
            ))
        traces.extend([
            line_trace(circle_points(center, row["Diameter"] / 2, rotation), name, color, width, showlegend, legendgroup=legendgroup),
            line_trace(circle_points(center, row["diameter"] / 2, rotation), name, color, width, False, legendgroup=legendgroup),
        ])
        return traces

    if surface_type == "rect":
        a, b = get_rect_size(row)
        traces = []
        if FILL_SURFACES:
            traces.append(rectangle_fill_trace(center, a, b, rotation, name, color, fill_opacity, legendgroup=legendgroup))
        traces.append(line_trace(rectangle_points(center, a, b, rotation), name, color, width, showlegend, legendgroup=legendgroup))
        return traces

    if surface_type == "latcyl":
        return cylinder_traces(
            center,
            row["Diameter"] / 2,
            row["Length"],
            rotation,
            name,
            color,
            width,
            showlegend,
            fill_opacity,
            legendgroup=legendgroup,
        )

    return [{
        "type": "scatter3d",
        "mode": "markers",
        "x": [row["11_x"]],
        "y": [row["12_y"]],
        "z": [row["13_z"]],
        "name": name,
        "showlegend": showlegend,
        "legendgroup": legendgroup or name,
        "marker": {"color": color, "size": MARKER_SIZE},
    }]


def surface_extent_points(row):
    """Warum: Diese Funktion trennt den Arbeitsschritt `surface extent points` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Gibt Punkte zurueck, die die geometrische Ausdehnung einer Flaeche beschreiben.
    """
    center = (row["11_x"], row["12_y"], row["13_z"])
    rotation = rotation_matrix(row.get("alpha"), row.get("beta"), row.get("gamma"))
    surface_type = str(row.get("Type_norm", row.get("Type", ""))).lower().strip()

    if surface_type == "circle":
        return circle_points(center, row["Diameter"] / 2, rotation)

    if surface_type == "ring":
        return circle_points(center, row["Diameter"] / 2, rotation)

    if surface_type == "rect":
        a, b = get_rect_size(row)
        return rectangle_points(center, a, b, rotation)

    if surface_type == "latcyl":
        radius = row["Diameter"] / 2
        length = row["Length"]
        t = np.linspace(0, 2 * np.pi, 80)
        circle1 = np.column_stack([
            radius * np.cos(t),
            radius * np.sin(t),
            np.zeros_like(t),
        ])
        circle2 = np.column_stack([
            radius * np.cos(t),
            radius * np.sin(t),
            np.full_like(t, length),
        ])
        return transform_points(np.vstack([circle1, circle2]), center, rotation)

    return np.array([[row["11_x"], row["12_y"], row["13_z"]]], dtype=float)


def build_scene_axis_ranges(surface_df, excluded_surface_df=None, padding_fraction=0.03):
    """Warum: Diese Funktion trennt den Arbeitsschritt `build scene axis ranges` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Berechnet feste Achsenbereiche aus aktiven und ausgeschlossenen Flaechen.
    """
    frames = [surface_df]
    if excluded_surface_df is not None and not excluded_surface_df.empty:
        frames.append(excluded_surface_df)

    points = []
    for _, row in pd.concat(frames, ignore_index=True).iterrows():
        row_points = surface_extent_points(row)
        if row_points.size:
            points.append(row_points)

    if not points:
        return {}

    all_points = np.vstack(points)
    axis_ranges = {}
    for axis_name, values in zip(("xaxis", "yaxis", "zaxis"), all_points.T):
        finite_values = values[np.isfinite(values)]
        if finite_values.size == 0:
            continue
        min_value = float(np.min(finite_values))
        max_value = float(np.max(finite_values))
        span = max_value - min_value
        padding = max(span * padding_fraction, 1.0)
        if span == 0:
            padding = 1.0
        axis_ranges[axis_name] = [min_value - padding, max_value + padding]
    return axis_ranges


def build_scene_aspectratio(axis_ranges):
    """Warum: Diese Funktion trennt den Arbeitsschritt `build scene aspectratio` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Berechnet ein festes Bildschirm-Seitenverhaeltnis aus fixen Achsenbereichen.
    """
    spans = {}
    for axis_name, axis_range in axis_ranges.items():
        if len(axis_range) != 2:
            continue
        span = abs(float(axis_range[1]) - float(axis_range[0]))
        if span > 0:
            spans[axis_name] = span

    if not spans:
        return {"x": 1.0, "y": 1.0, "z": 1.0}

    min_span = min(spans.values())
    return {
        "x": spans.get("xaxis", min_span) / min_span,
        "y": spans.get("yaxis", min_span) / min_span,
        "z": spans.get("zaxis", min_span) / min_span,
    }


def get_cluster_material(surface_by_label, labels):
    """Warum: Diese Funktion trennt den Arbeitsschritt `get cluster material` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Gibt eine abgeleitete Information in kompakter Form zurueck.
    """
    materials = []
    for label in labels:
        if label in surface_by_label.index:
            material = str(surface_by_label.loc[label].get("10_MaterialName", "")).strip()
            if material:
                materials.append(material)
    unique_materials = sorted(set(materials))
    if len(unique_materials) == 1:
        return unique_materials[0]
    if len(unique_materials) > 1:
        return "gemischt"
    return "unbekannt"


def build_3d_traces(surface_df, clusters, excluded_surface_df=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `build 3d traces` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Erzeugt aus vorbereiteten Eingaben eine abgeleitete Struktur fuer den naechsten Schritt.
    """
    traces = []
    surface_df = surface_df.reset_index(drop=True).copy()
    surface_by_label = surface_df.set_index("Element_ID", drop=False)

    for cluster_no, (cluster_label, labels) in enumerate(clusters.items(), start=1):
        color = CLUSTER_COLORS[(cluster_no - 1) % len(CLUSTER_COLORS)]
        material = get_cluster_material(surface_by_label, labels)
        legend_name = f"Cluster {cluster_no} ({material})"
        legendgroup = f"cluster-{cluster_no}"
        legend_added = False

        for label in labels:
            label = str(label)
            if label not in surface_by_label.index:
                continue
            row = surface_by_label.loc[label]
            row_traces = surface_traces(
                row,
                legend_name,
                color,
                width=SURFACE_LINE_WIDTH,
                showlegend=not legend_added,
                fill_opacity=SURFACE_FILL_OPACITY,
                legendgroup=legendgroup,
            )
            traces.extend(row_traces)
            legend_added = True

    if excluded_surface_df is not None and not excluded_surface_df.empty:
        for _, row in excluded_surface_df.iterrows():
            row_traces = surface_traces(
                row,
                "Ausgeschlossen",
                "#888888",
                width=EXCLUDED_SURFACE_LINE_WIDTH,
                showlegend=False,
                fill_opacity=EXCLUDED_SURFACE_FILL_OPACITY,
                legendgroup="excluded-surfaces",
            )
            traces.extend(row_traces)

    return traces


def build_dendrogram_traces(hierarchy, surface_df=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `build dendrogram traces` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Erzeugt aus vorbereiteten Eingaben eine abgeleitete Struktur fuer den naechsten Schritt.
    """
    children = hierarchy["children"]
    heights = hierarchy["heights"]
    roots = hierarchy["roots"]
    steps = hierarchy.get("steps", {})
    x_positions = {}
    leaf_labels = {}
    next_x = [0]

    def display_label(label):
        """Warum: Diese Funktion trennt den Arbeitsschritt `display label` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
        Was: Kapselt die Logik fuer display label, damit der Ablauf lesbar und wiederverwendbar bleibt.
        """
        idx_text = str(label).split("__")[0]
        if surface_df is None or "Element_ID" not in surface_df.columns:
            return idx_text
        surface_by_label = surface_df.set_index("Element_ID", drop=False)
        if str(label) not in surface_by_label.index:
            return str(label)
        name = str(surface_by_label.loc[str(label)].get("Name", "")).strip()
        return f"{idx_text} {name}" if name else idx_text

    def assign_positions(node):
        """Warum: Diese Funktion trennt den Arbeitsschritt `assign positions` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
        Was: Kapselt die Logik fuer assign positions, damit der Ablauf lesbar und wiederverwendbar bleibt.
        """
        if node not in children:
            x_positions[node] = next_x[0]
            leaf_labels[next_x[0]] = display_label(node)
            next_x[0] += 1
            return x_positions[node]
        left, right = children[node]
        left_x = assign_positions(left)
        right_x = assign_positions(right)
        x_positions[node] = (left_x + right_x) / 2
        return x_positions[node]

    for root in roots:
        assign_positions(root)

    traces = []
    step_x = []
    step_y = []
    step_text = []

    def add_segment(xs, ys):
        """Warum: Diese Funktion trennt den Arbeitsschritt `add segment` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
        Was: Kapselt die Logik fuer add segment, damit der Ablauf lesbar und wiederverwendbar bleibt.
        """
        traces.append({
            "type": "scatter",
            "mode": "lines",
            "x": xs,
            "y": ys,
            "line": {"color": "black", "width": DENDROGRAM_LINE_WIDTH},
            "showlegend": False,
            "hoverinfo": "skip",
        })

    def draw_node(node):
        """Warum: Diese Funktion trennt den Arbeitsschritt `draw node` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
        Was: Zeichnet ein einzelnes geometrisches oder UI-bezogenes Element.
        """
        if node not in children:
            return
        left, right = children[node]
        draw_node(left)
        draw_node(right)
        left_x = x_positions[left]
        right_x = x_positions[right]
        left_y = heights[left]
        right_y = heights[right]
        y = heights[node]
        add_segment([left_x, left_x], [left_y, y])
        add_segment([right_x, right_x], [right_y, y])
        add_segment([left_x, right_x], [y, y])
        if node in steps:
            step_x.append(x_positions[node])
            step_y.append(y)
            step_text.append(str(steps[node]))

    for root in roots:
        draw_node(root)

    if step_x:
        traces.append({
            "type": "scatter",
            "mode": "text",
            "x": step_x,
            "y": step_y,
            "text": step_text,
            "textfont": {"color": "red", "size": DENDROGRAM_STEP_TEXT_SIZE},
            "textangle": -90,
            "showlegend": False,
            "hoverinfo": "text",
        })

    return traces, leaf_labels


def html_page(title, plot_div_id, traces, layout, enable_3d_controls=False):
    """Warum: Diese Funktion trennt den Arbeitsschritt `html page` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer html page, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    camera_presets_json = json.dumps(CAMERA_PRESETS)
    default_camera_name_json = json.dumps(DEFAULT_CAMERA_PRESET)
    stable_scene_layout = {}
    if enable_3d_controls:
        scene = layout.get("scene", {})
        for axis_name in ("xaxis", "yaxis", "zaxis"):
            axis_layout = scene.get(axis_name, {})
            if "range" in axis_layout:
                stable_scene_layout[f"scene.{axis_name}.range"] = axis_layout["range"]
            title_layout = axis_layout.get("title", {})
            if isinstance(title_layout, dict) and "standoff" in title_layout:
                stable_scene_layout[f"scene.{axis_name}.title.standoff"] = title_layout["standoff"]
        if "aspectmode" in scene:
            stable_scene_layout["scene.aspectmode"] = scene["aspectmode"]
        if "aspectratio" in scene:
            stable_scene_layout["scene.aspectratio"] = scene["aspectratio"]
    stable_scene_layout_json = json.dumps(stable_scene_layout)
    controls_css = """
    .plot-controls {
      position: fixed;
      left: 12px;
      top: 12px;
      z-index: 10;
      display: flex;
      gap: 6px;
      flex-wrap: wrap;
      max-width: 520px;
    }
    .plot-controls button {
      border: 1px solid #9ca3af;
      background: rgba(255, 255, 255, 0.92);
      color: #111827;
      font: 13px Arial, sans-serif;
      padding: 6px 9px;
      border-radius: 4px;
      cursor: pointer;
    }
    .plot-controls button:hover {
      background: #e5eef9;
    }
    .axis-font-control {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      border: 1px solid #9ca3af;
      background: rgba(255, 255, 255, 0.92);
      color: #111827;
      font: 13px Arial, sans-serif;
      padding: 4px 7px;
      border-radius: 4px;
    }
    .axis-font-control input[type="range"] {
      width: 110px;
    }
    .axis-font-control input[type="number"] {
      width: 48px;
      box-sizing: border-box;
      font: 13px Arial, sans-serif;
    }
    .camera-readout {
      position: fixed;
      left: 12px;
      bottom: 12px;
      z-index: 10;
      width: min(680px, calc(100vw - 24px));
      box-sizing: border-box;
      border: 1px solid #9ca3af;
      background: rgba(255, 255, 255, 0.94);
      color: #111827;
      font: 12px/1.35 Consolas, Monaco, monospace;
      padding: 8px 10px;
      white-space: pre-wrap;
    }
"""
    controls_html = f"""
  <div class="plot-controls">
    <button type="button" id="{plot_div_id}-toggle-excluded">Ausgeschlossene Flaechen</button>
    <button type="button" id="{plot_div_id}-preset-paper">Paper</button>
    <button type="button" id="{plot_div_id}-preset-iso">ISO</button>
    <button type="button" id="{plot_div_id}-preset-front">Front</button>
    <button type="button" id="{plot_div_id}-preset-side">Side</button>
    <button type="button" id="{plot_div_id}-preset-top">Top</button>
    <button type="button" id="{plot_div_id}-rot-left">Links drehen</button>
    <button type="button" id="{plot_div_id}-rot-right">Rechts drehen</button>
    <button type="button" id="{plot_div_id}-reset-camera">Reset Paper</button>
    <label class="axis-font-control" for="{plot_div_id}-axis-font-size">
      Achsenschrift
      <input type="range" id="{plot_div_id}-axis-font-size" min="8" max="28" step="1" value="{AXIS_FONT_SIZE}">
      <input type="number" id="{plot_div_id}-axis-font-size-number" min="8" max="28" step="1" value="{AXIS_FONT_SIZE}">
    </label>
  </div>
  <div class="camera-readout" id="{plot_div_id}-camera-readout"></div>
""" if enable_3d_controls else ""
    controls_js = f"""
    function init3DControls() {{
      const plot = document.getElementById("{plot_div_id}");
      const readout = document.getElementById("{plot_div_id}-camera-readout");
      let excludedVisible = true;
      const excludedIndices = traces
        .map((trace, index) => trace.name === "Ausgeschlossen" ? index : -1)
        .filter(index => index >= 0);
      const stableSceneLayout = {stable_scene_layout_json};
      const cameraPresets = {camera_presets_json};
      const defaultCameraName = {default_camera_name_json};
      const axisFontSlider = document.getElementById("{plot_div_id}-axis-font-size");
      const axisFontNumber = document.getElementById("{plot_div_id}-axis-font-size-number");

      function applyStableSceneLayout() {{
        return Plotly.relayout(plot, stableSceneLayout);
      }}

      function cloneCamera(camera) {{
        return JSON.parse(JSON.stringify(camera));
      }}

      function currentCamera() {{
        const scene = plot.layout.scene || {{}};
        return cloneCamera(scene.camera || cameraPresets[defaultCameraName]);
      }}

      function formatVector(label, vector) {{
        const value = vector || {{x: 0, y: 0, z: 0}};
        const x = Number(value.x || 0).toFixed(6);
        const y = Number(value.y || 0).toFixed(6);
        const z = Number(value.z || 0).toFixed(6);
        return `${{label}}: x=${{x}}, y=${{y}}, z=${{z}}`;
      }}

      function updateReadout() {{
        const camera = currentCamera();
        const projection = (camera.projection && camera.projection.type) || "perspective";
        readout.textContent = [
          "Kamera fuer reproduzierbare Exporte:",
          formatVector("eye", camera.eye),
          formatVector("center", camera.center),
          formatVector("up", camera.up),
          `projection: ${{projection}}`,
          "JSON: " + JSON.stringify(camera)
        ].join("\\n");
      }}

      function setCamera(camera) {{
        Plotly.relayout(plot, {{"scene.camera": cloneCamera(camera)}}).then(updateReadout);
      }}

      function setPreset(name) {{
        setCamera(cameraPresets[name]);
      }}

      function rotateY(angle) {{
        const camera = currentCamera();
        const eye = camera.eye || cameraPresets[defaultCameraName].eye;
        const c = Math.cos(angle);
        const s = Math.sin(angle);
        camera.eye = {{
          x: eye.x * c + eye.z * s,
          y: eye.y,
          z: -eye.x * s + eye.z * c
        }};
        setCamera(camera);
      }}

      function setAxisFontSize(rawSize) {{
        const size = Math.max(8, Math.min(28, Number(rawSize) || {AXIS_FONT_SIZE}));
        axisFontSlider.value = String(size);
        axisFontNumber.value = String(size);
        Plotly.relayout(plot, {{
          "scene.xaxis.title.font.size": size,
          "scene.yaxis.title.font.size": size,
          "scene.zaxis.title.font.size": size,
          "scene.xaxis.tickfont.size": size,
          "scene.yaxis.tickfont.size": size,
          "scene.zaxis.tickfont.size": size
        }});
      }}

      document.getElementById("{plot_div_id}-toggle-excluded").addEventListener("click", () => {{
        excludedVisible = !excludedVisible;
        if (excludedIndices.length > 0) {{
          Plotly.restyle(plot, {{visible: excludedVisible ? true : "legendonly"}}, excludedIndices)
            .then(applyStableSceneLayout);
        }} else {{
          applyStableSceneLayout();
        }}
      }});
      document.getElementById("{plot_div_id}-preset-paper").addEventListener("click", () => setPreset("paper"));
      document.getElementById("{plot_div_id}-preset-iso").addEventListener("click", () => setPreset("iso"));
      document.getElementById("{plot_div_id}-preset-front").addEventListener("click", () => setPreset("front"));
      document.getElementById("{plot_div_id}-preset-side").addEventListener("click", () => setPreset("side"));
      document.getElementById("{plot_div_id}-preset-top").addEventListener("click", () => setPreset("top"));
      document.getElementById("{plot_div_id}-rot-left").addEventListener("click", () => rotateY(-Math.PI / 12));
      document.getElementById("{plot_div_id}-rot-right").addEventListener("click", () => rotateY(Math.PI / 12));
      document.getElementById("{plot_div_id}-reset-camera").addEventListener("click", () => setPreset(defaultCameraName));
      axisFontSlider.addEventListener("input", () => setAxisFontSize(axisFontSlider.value));
      axisFontNumber.addEventListener("input", () => setAxisFontSize(axisFontNumber.value));
      plot.on("plotly_relayout", updateReadout);
      applyStableSceneLayout();
      setAxisFontSize(axisFontSlider.value);
      setPreset(defaultCameraName);
    }}
""" if enable_3d_controls else ""
    after_plot_js = ".then(init3DControls)" if enable_3d_controls else ""
    return f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>{title}</title>
  <script src="{PLOTLY_CDN}"></script>
  <style>
    html, body {{ width: 100%; height: 100%; margin: 0; }}
    #{plot_div_id} {{ width: 100vw; height: 100vh; }}
{controls_css if enable_3d_controls else ""}
  </style>
</head>
<body>
{controls_html}
  <div id="{plot_div_id}"></div>
  <script>
    const traces = {json.dumps(traces)};
    const layout = {json.dumps(layout)};
{controls_js}
    Plotly.newPlot("{plot_div_id}", traces, layout, {{responsive: true}}){after_plot_js};
  </script>
</body>
</html>
"""


def next_output_dir(base_dir="out", suffix="", timestamp_dir=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `next output dir` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Kapselt die Logik fuer next output dir, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    if timestamp_dir is None:
        timestamp_dir = Path(base_dir) / datetime.now().strftime("%y%m%d-%H%M")
    else:
        timestamp_dir = Path(timestamp_dir)

    timestamp_dir.mkdir(parents=True, exist_ok=True)

    version = 1
    while True:
        out_dir = timestamp_dir / f"v{version:03d}{suffix}"
        if not out_dir.exists():
            out_dir.mkdir()
            return out_dir
        version += 1


def save_plotly_outputs(
    surface_df,
    clusters,
    hierarchy,
    excluded_surface_df=None,
    base_dir="out",
    suffix="",
    timestamp_dir=None,
):
    """Warum: Diese Funktion trennt den Arbeitsschritt `save plotly outputs` klar vom restlichen Ablauf von den Plotly-Export der Cluster und Hierarchie.
    Was: Speichert erzeugte Daten dauerhaft fuer spaetere Pipeline-Schritte.
    """
    out_dir = next_output_dir(
        base_dir=base_dir,
        suffix=suffix,
        timestamp_dir=timestamp_dir,
    )

    plot3d_traces = build_3d_traces(surface_df, clusters, excluded_surface_df)
    scene_axis_ranges = build_scene_axis_ranges(surface_df, excluded_surface_df)
    scene_aspectratio = build_scene_aspectratio(scene_axis_ranges)
    plot3d_layout = {
        "title": "Cluster der Wirkflaechen-Geometrien",
        "scene": {
            "xaxis": {
                "title": {
                    "text": "X [mm]",
                    "font": {"size": AXIS_FONT_SIZE},
                    "standoff": AXIS_TITLE_STANDOFF,
                },
                "tickfont": {"size": AXIS_FONT_SIZE},
                **({"range": scene_axis_ranges["xaxis"]} if "xaxis" in scene_axis_ranges else {}),
            },
            "yaxis": {
                "title": {
                    "text": "Y [mm]",
                    "font": {"size": AXIS_FONT_SIZE},
                    "standoff": AXIS_TITLE_STANDOFF,
                },
                "tickfont": {"size": AXIS_FONT_SIZE},
                **({"range": scene_axis_ranges["yaxis"]} if "yaxis" in scene_axis_ranges else {}),
            },
            "zaxis": {
                "title": {
                    "text": "Z [mm]",
                    "font": {"size": AXIS_FONT_SIZE},
                    "standoff": AXIS_TITLE_STANDOFF,
                },
                "tickfont": {"size": AXIS_FONT_SIZE},
                **({"range": scene_axis_ranges["zaxis"]} if "zaxis" in scene_axis_ranges else {}),
            },
            "aspectmode": "manual",
            "aspectratio": scene_aspectratio,
            # Startet jeden HTML-Plot mit derselben Kamera. Die Buttons im HTML
            # verwenden dieselben Presets und zeigen die aktuellen Zahlen unten an.
            "camera": CAMERA_PRESETS[DEFAULT_CAMERA_PRESET],
        },
        "legend": {
            "x": 0.99,
            "y": 0.99,
            "xanchor": "right",
            "yanchor": "top",
            # Ein Klick auf einen Cluster in der Legende blendet alle Traces
            # dieses Clusters aus: Kanten, Flaechenfuellung und Zylindersegmente.
            "groupclick": "togglegroup",
        },
        "margin": {"l": 0, "r": 0, "t": 40, "b": 0},
        "uirevision": "fixed-scene",
    }
    (out_dir / "cluster_3d.html").write_text(
        html_page("Cluster 3D", "cluster3d", plot3d_traces, plot3d_layout, enable_3d_controls=True),
        encoding="utf-8",
    )

    dendro_traces, leaf_labels = build_dendrogram_traces(hierarchy, surface_df)
    dendro_layout = {
        "title": "Clustering-Hierarchie",
        "xaxis": {
            "tickmode": "array",
            "tickvals": list(leaf_labels.keys()),
            "ticktext": list(leaf_labels.values()),
            "tickangle": -90,
        },
        "yaxis": {"title": "Distanz = 1 - Aehnlichkeit"},
        "margin": {"l": 60, "r": 20, "t": 40, "b": 220},
    }
    (out_dir / "dendrogramm.html").write_text(
        html_page("Dendrogramm", "dendrogramm", dendro_traces, dendro_layout),
        encoding="utf-8",
    )

    return out_dir
