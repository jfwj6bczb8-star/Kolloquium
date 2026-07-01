import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from lib99_surface_geometry import get_rect_size, rotation_matrix
from lib99_surface_visualization import (
    draw_circle,
    draw_ring,
    draw_rectangle,
    draw_cylinder,
    maximize_figure_window,
    set_axes_to_surface_limits,
    use_large_3d_axes,
)


def draw_surface_row(ax, row, color, linewidth=1.8, linestyle="-"):
    """Warum: Diese Funktion trennt den Arbeitsschritt `draw surface row` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
    Was: Zeichnet ein einzelnes geometrisches oder UI-bezogenes Element.
    """
    center = (row["11_x"], row["12_y"], row["13_z"])
    rotation = rotation_matrix(row["alpha"], row["beta"], row["gamma"])
    surface_type = str(row.get("Type_norm", "")).lower().strip()

    if surface_type == "circle":
        draw_circle(ax, center, row["Diameter"] / 2, rotation, color=color, linewidth=linewidth, linestyle=linestyle)
    elif surface_type == "ring":
        draw_ring(ax, center, row["Diameter"] / 2, row["diameter"] / 2, rotation, color=color, linewidth=linewidth, linestyle=linestyle)
    elif surface_type == "rect":
        a, b = get_rect_size(row)
        draw_rectangle(ax, center, a, b, rotation, color=color, linewidth=linewidth, linestyle=linestyle)
    elif surface_type == "latcyl":
        draw_cylinder(ax, center, row["Diameter"] / 2, row["Length"], rotation, color=color, linewidth=linewidth, linestyle=linestyle)
    else:
        ax.scatter(row["11_x"], row["12_y"], row["13_z"], s=40, marker="x", color=color)


def plot_reference_surfaces(ax, excluded_surface_df):
    """Warum: Diese Funktion trennt den Arbeitsschritt `plot reference surfaces` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
    Was: Erzeugt eine Visualisierung aus den vorhandenen Daten.
    """
    if excluded_surface_df is None or excluded_surface_df.empty:
        return 0

    plotted_count = 0
    for _, row in excluded_surface_df.iterrows():
        draw_surface_row(ax, row, color="0.55", linewidth=1.2, linestyle=":")
        plotted_count += 1

    return plotted_count


def plot_clusters_centers(
    surface_df,
    clusters,
    excluded_surface_df=None,
    figsize=(24, 10),
    ax_position=(-0.06, -0.08, 1.12, 1.14),
    maximize_window=True,
    legend_outside=False,
    floating_legend=True,
):
    """Warum: Diese Funktion trennt den Arbeitsschritt `plot clusters centers` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
    Was: Erzeugt eine Visualisierung aus den vorhandenen Daten.
    """
    fig = plt.figure(figsize=figsize)
    ax = fig.add_subplot(111, projection="3d")
    maximize_figure_window(fig, enabled=maximize_window)
    use_large_3d_axes(fig, ax, ax_position=ax_position)

    surface_df = surface_df.reset_index(drop=True).copy()
    surface_by_label = surface_df.set_index("Element_ID", drop=False)
    cluster_colors = get_cluster_colors(clusters)
    legend_handles = []

    for cluster_no, (cluster_label, labels) in enumerate(clusters.items(), start=1):
        color = cluster_colors[cluster_label]
        plotted_count = 0
        cluster_labels = []

        for label in labels:
            label = str(label)
            if label not in surface_by_label.index:
                print(f"Warnung: Index nicht gefunden: {label}")
                continue

            row = surface_by_label.loc[label]
            cluster_labels.append(label)
            draw_surface_row(ax, row, color=color)
            plotted_count += 1

        if cluster_labels:
            material_label = get_cluster_material_label(surface_by_label.loc[cluster_labels])
        else:
            material_label = "unbekannt"

        print(f"Cluster {cluster_no}: {plotted_count} Flaechen geplottet")

        if plotted_count > 0:
            legend_handles.append(
                Line2D([0], [0], color=color, lw=2, label=f"Cluster {cluster_no} ({material_label})")
            )

    reference_count = plot_reference_surfaces(ax, excluded_surface_df)
    if reference_count > 0:
        print(f"Referenz: {reference_count} ausgeschlossene Flaechen geplottet")
        legend_handles.append(
            Line2D([0], [0], color="0.55", lw=1.5, linestyle=":", label="Ausgeschlossen")
        )

    ax.set_xlabel("X [mm]")
    ax.set_ylabel("Y [mm]")
    ax.set_zlabel("Z [mm]")
    ax.set_title("Cluster der Wirkflaechen-Geometrien")
    ax.grid(True)

    if legend_handles:
        if legend_outside:
            legend = ax.legend(handles=legend_handles, loc="upper left", bbox_to_anchor=(1.01, 1.0))
        else:
            legend = ax.legend(
                handles=legend_handles,
                loc="upper right",
                fontsize=8,
                borderaxespad=0.2,
                framealpha=0.75,
            )
        if floating_legend:
            legend.set_draggable(True)

    limit_df = (
        pd.concat([surface_df, excluded_surface_df], ignore_index=True)
        if excluded_surface_df is not None and not excluded_surface_df.empty
        else surface_df
    )
    set_axes_to_surface_limits(ax, limit_df)

    plt.show()


def plot_clustering_hierarchy(
    hierarchy,
    surface_df=None,
    ax_position=(0.035, 0.18, 0.955, 0.76),
    compress_y_axis=True,
    y_scale_mode="piecewise_distance",
    y_detail_limit=0.05,
    y_detail_tick=0.01,
    y_detail_fraction=0.68,
    y_log_epsilon=1e-6,
    show_merge_step_labels=True,
    maximize_window=True,
):
    """Warum: Diese Funktion trennt den Arbeitsschritt `plot clustering hierarchy` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
    Was: Erzeugt eine Visualisierung aus den vorhandenen Daten.
    """
    children = hierarchy["children"]
    heights = hierarchy["heights"]
    roots = hierarchy["roots"]
    steps = hierarchy.get("steps", {})
    max_height = max(heights.values()) if heights else 1.0

    def y_to_plot(y):
        """Warum: Diese Funktion trennt den Arbeitsschritt `y to plot` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
        Was: Kapselt die Logik fuer y to plot, damit der Ablauf lesbar und wiederverwendbar bleibt.
        """
        if y_scale_mode == "linear_distance" or not compress_y_axis:
            return y

        if y_scale_mode == "log_distance":
            return -np.log10(y + y_log_epsilon)

        if max_height <= y_detail_limit:
            return y

        if y <= y_detail_limit:
            return (y / y_detail_limit) * y_detail_fraction

        upper_span = max_height - y_detail_limit
        if upper_span <= 0:
            return y_detail_fraction

        return y_detail_fraction + ((y - y_detail_limit) / upper_span) * (1.0 - y_detail_fraction)

    def configure_y_axis():
        """Warum: Diese Funktion trennt den Arbeitsschritt `configure y axis` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
        Was: Kapselt die Logik fuer configure y axis, damit der Ablauf lesbar und wiederverwendbar bleibt.
        """
        if y_scale_mode == "linear_distance" or not compress_y_axis:
            return

        if y_scale_mode == "log_distance":
            base_ticks = [
                0.0,
                0.000001,
                0.00001,
                0.0001,
                0.001,
                0.005,
                0.01,
                0.02,
                0.05,
                0.1,
                0.2,
                0.3,
            ]
            ticks = [tick for tick in base_ticks if tick <= max_height + 1e-12]
            if max_height not in ticks:
                ticks.append(max_height)

            ticks = sorted(set(ticks))
            ax.set_yticks([y_to_plot(tick) for tick in ticks])
            ax.set_yticklabels([f"{tick:.6f}".rstrip("0").rstrip(".") for tick in ticks])
            ax.set_ylim(y_to_plot(max_height) * 0.98, y_to_plot(0.0) * 1.02)
            return

        ticks = []
        tick = 0.0
        while tick <= min(y_detail_limit, max_height) + 1e-12:
            ticks.append(round(tick, 10))
            tick += y_detail_tick

        if max_height > y_detail_limit:
            coarse_step = 0.05
            tick = y_detail_limit + coarse_step
            while tick < max_height:
                ticks.append(round(tick, 10))
                tick += coarse_step
            ticks.append(max_height)

        ticks = sorted(set(ticks))
        ax.set_yticks([y_to_plot(tick) for tick in ticks])
        ax.set_yticklabels([f"{tick:.3f}".rstrip("0").rstrip(".") for tick in ticks])
        ax.set_ylim(0, y_to_plot(max_height) * 1.04 if max_height > 0 else 1.0)

    x_positions = {}
    leaf_labels = {}
    next_x = [0]

    def assign_positions(node):
        """Warum: Diese Funktion trennt den Arbeitsschritt `assign positions` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
        Was: Kapselt die Logik fuer assign positions, damit der Ablauf lesbar und wiederverwendbar bleibt.
        """
        if node not in children:
            x_positions[node] = next_x[0]
            leaf_labels[next_x[0]] = get_surface_display_label(node, surface_df)
            next_x[0] += 1
            return x_positions[node]

        left, right = children[node]
        left_x = assign_positions(left)
        right_x = assign_positions(right)
        x_positions[node] = (left_x + right_x) / 2
        return x_positions[node]

    for root in roots:
        assign_positions(root)

    fig_width = max(14, len(leaf_labels) * 0.28)
    fig = plt.figure(figsize=(fig_width, 9))
    ax = fig.add_subplot(111)
    maximize_figure_window(fig, enabled=maximize_window)
    fig.subplots_adjust(left=0.00, right=1.00, bottom=0.00, top=1.00)
    ax.set_position(ax_position)

    def draw_node(node):
        """Warum: Diese Funktion trennt den Arbeitsschritt `draw node` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
        Was: Zeichnet ein einzelnes geometrisches oder UI-bezogenes Element.
        """
        if node not in children:
            return

        left, right = children[node]
        draw_node(left)
        draw_node(right)

        left_x = x_positions[left]
        right_x = x_positions[right]
        left_y = y_to_plot(heights[left])
        right_y = y_to_plot(heights[right])
        y = y_to_plot(heights[node])

        ax.plot([left_x, left_x], [left_y, y], color="black", linewidth=1.2)
        ax.plot([right_x, right_x], [right_y, y], color="black", linewidth=1.2)
        ax.plot([left_x, right_x], [y, y], color="black", linewidth=1.2)

        if show_merge_step_labels and node in steps:
            ax.text(
                x_positions[node],
                y,
                str(steps[node]),
                fontsize=7,
                ha="center",
                va="bottom",
                color="tab:red",
                rotation=90
            )

    for root in roots:
        draw_node(root)

    fig.text(0.5, 0.985, "Clustering-Hierarchie", ha="center", va="top", fontsize=12)
    fig.text(
        0.008,
        0.56,
        "Distanz = 1 - Aehnlichkeit",
        ha="left",
        va="center",
        rotation=90,
        fontsize=10
    )
    ax.set_xticks(list(leaf_labels.keys()))
    ax.set_xticklabels([leaf_labels[i] for i in leaf_labels.keys()], rotation=90, fontsize=7)
    ax.grid(True, axis="y", alpha=0.3)
    configure_y_axis()

    plt.show()


def get_cluster_colors(clusters):
    """Warum: Diese Funktion trennt den Arbeitsschritt `get cluster colors` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
    Was: Gibt eine abgeleitete Information in kompakter Form zurueck.
    """
    cmap = plt.get_cmap("tab20")
    return {
        label: cmap(i % cmap.N)
        for i, label in enumerate(clusters.keys())
    }


def get_cluster_material_label(cluster_rows):
    """Warum: Diese Funktion trennt den Arbeitsschritt `get cluster material label` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
    Was: Gibt eine abgeleitete Information in kompakter Form zurueck.
    """
    if "10_MAT_ID" not in cluster_rows.columns:
        return "unbekannt"

    material_ids = (
        cluster_rows["10_MAT_ID"]
        .fillna("")
        .astype(str)
        .str.strip()
    )
    material_ids = material_ids[material_ids != ""].unique()

    if len(material_ids) == 0:
        return "unbekannt"

    if len(material_ids) > 1:
        return "gemischt"

    if "10_MaterialName" in cluster_rows.columns:
        material_names = (
            cluster_rows["10_MaterialName"]
            .fillna("")
            .astype(str)
            .str.strip()
        )
        material_names = material_names[material_names != ""].unique()

        if len(material_names) == 1:
            return material_names[0]

    return material_ids[0]


def get_surface_display_label(label, surface_df=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `get surface display label` klar vom restlichen Ablauf von das Modul lib99_cluster_visualization.py.
    Was: Gibt eine abgeleitete Information in kompakter Form zurueck.
    """
    idx_text = str(label).split("__")[0]

    if surface_df is None:
        return idx_text

    if "Element_ID" not in surface_df.columns:
        return str(label)

    label = str(label)
    surface_by_label = surface_df.set_index("Element_ID", drop=False)
    if label not in surface_by_label.index:
        return str(label)

    name = str(surface_by_label.loc[label].get("Name", "")).strip()
    if not name:
        return idx_text

    return f"{idx_text} {name}"
