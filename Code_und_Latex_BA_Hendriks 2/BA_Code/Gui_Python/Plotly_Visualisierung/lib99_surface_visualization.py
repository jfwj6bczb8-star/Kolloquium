import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from lib99_surface_geometry import transform_points


def draw_circle(ax, center, radius, rotation, color="blue", linewidth=1.5, linestyle="-"):
    """Warum: Diese Funktion trennt den Arbeitsschritt `draw circle` klar vom restlichen Ablauf von Matplotlib-Visualisierung der Wirkflaechen.
    Was: Zeichnet ein einzelnes geometrisches oder UI-bezogenes Element.
    """
    t = np.linspace(0, 2 * np.pi, 120)
    local = np.column_stack([
        radius * np.cos(t),
        radius * np.sin(t),
        np.zeros_like(t)
    ])
    pts = transform_points(local, center, rotation)
    ax.plot(pts[:, 0], pts[:, 1], pts[:, 2], color=color, linewidth=linewidth, linestyle=linestyle)


def draw_ring(ax, center, r_outer, r_inner, rotation, color="red", linewidth=1.5, linestyle="-"):
    """Warum: Diese Funktion trennt den Arbeitsschritt `draw ring` klar vom restlichen Ablauf von Matplotlib-Visualisierung der Wirkflaechen.
    Was: Zeichnet ein einzelnes geometrisches oder UI-bezogenes Element.
    """
    draw_circle(ax, center, r_outer, rotation, color=color, linewidth=linewidth, linestyle=linestyle)
    draw_circle(ax, center, r_inner, rotation, color=color, linewidth=linewidth, linestyle=linestyle)


def draw_rectangle(ax, center, a, b, rotation, color="green", linewidth=1.5, linestyle="-"):
    """Warum: Diese Funktion trennt den Arbeitsschritt `draw rectangle` klar vom restlichen Ablauf von Matplotlib-Visualisierung der Wirkflaechen.
    Was: Zeichnet ein einzelnes geometrisches oder UI-bezogenes Element.
    """
    local = np.array([
        [-a / 2, -b / 2, 0],
        [a / 2, -b / 2, 0],
        [a / 2, b / 2, 0],
        [-a / 2, b / 2, 0],
        [-a / 2, -b / 2, 0]
    ])
    pts = transform_points(local, center, rotation)
    ax.plot(pts[:, 0], pts[:, 1], pts[:, 2], color=color, linewidth=linewidth, linestyle=linestyle)


def draw_cylinder(ax, center, radius, length, rotation, color="black", linewidth=1.5, linestyle="-"):
    """Warum: Diese Funktion trennt den Arbeitsschritt `draw cylinder` klar vom restlichen Ablauf von Matplotlib-Visualisierung der Wirkflaechen.
    Was: Zeichnet ein einzelnes geometrisches oder UI-bezogenes Element.
    """
    t = np.linspace(0, 2 * np.pi, 80)

    circle1 = np.column_stack([
        radius * np.cos(t),
        radius * np.sin(t),
        np.zeros_like(t)
    ])

    circle2 = np.column_stack([
        radius * np.cos(t),
        radius * np.sin(t),
        np.full_like(t, length)
    ])

    pts1 = transform_points(circle1, center, rotation)
    pts2 = transform_points(circle2, center, rotation)

    ax.plot(pts1[:, 0], pts1[:, 1], pts1[:, 2], color=color, linewidth=linewidth, linestyle=linestyle)
    ax.plot(pts2[:, 0], pts2[:, 1], pts2[:, 2], color=color, linewidth=linewidth, linestyle=linestyle)

    for i in range(0, len(t), 10):
        ax.plot(
            [pts1[i, 0], pts2[i, 0]],
            [pts1[i, 1], pts2[i, 1]],
            [pts1[i, 2], pts2[i, 2]],
            color=color,
            linewidth=max(0.6, linewidth * 0.4),
            linestyle=linestyle
        )


def set_axes_equal(ax):
    """Warum: Diese Funktion trennt den Arbeitsschritt `set axes equal` klar vom restlichen Ablauf von Matplotlib-Visualisierung der Wirkflaechen.
    Was: Kapselt die Logik fuer set axes equal, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    x_limits = ax.get_xlim3d()
    y_limits = ax.get_ylim3d()
    z_limits = ax.get_zlim3d()

    max_range = max(
        abs(x_limits[1] - x_limits[0]),
        abs(y_limits[1] - y_limits[0]),
        abs(z_limits[1] - z_limits[0])
    )

    x_middle = np.mean(x_limits)
    y_middle = np.mean(y_limits)
    z_middle = np.mean(z_limits)

    ax.set_xlim3d([x_middle - max_range / 2, x_middle + max_range / 2])
    ax.set_ylim3d([y_middle - max_range / 2, y_middle + max_range / 2])
    ax.set_zlim3d([z_middle - max_range / 2, z_middle + max_range / 2])


def zoom_to_box(ax, xlim=None, ylim=None, zlim=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `zoom to box` klar vom restlichen Ablauf von Matplotlib-Visualisierung der Wirkflaechen.
    Was: Kapselt die Logik fuer zoom to box, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    if xlim is not None:
        ax.set_xlim(*xlim)
    if ylim is not None:
        ax.set_ylim(*ylim)
    if zlim is not None:
        ax.set_zlim(*zlim)


def get_axis_limits_from_surface_df(df, padding_ratio=0.05):
    """Warum: Diese Funktion trennt den Arbeitsschritt `get axis limits from surface df` klar vom restlichen Ablauf von Matplotlib-Visualisierung der Wirkflaechen.
    Was: Gibt eine abgeleitete Information in kompakter Form zurueck.
    """
    coords = df[["11_x", "12_y", "13_z"]].apply(pd.to_numeric, errors="coerce")

    limits = []
    for col in ["11_x", "12_y", "13_z"]:
        min_value = coords[col].min()
        max_value = coords[col].max()

        if pd.isna(min_value) or pd.isna(max_value):
            limits.append((0.0, 1.0))
            continue

        span = max_value - min_value
        padding = span * padding_ratio if span > 0 else 1.0
        limits.append((min_value - padding, max_value + padding))

    return limits


def set_axes_to_surface_limits(ax, df):
    """Warum: Diese Funktion trennt den Arbeitsschritt `set axes to surface limits` klar vom restlichen Ablauf von Matplotlib-Visualisierung der Wirkflaechen.
    Was: Kapselt die Logik fuer set axes to surface limits, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    xlim, ylim, zlim = get_axis_limits_from_surface_df(df)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_zlim(*zlim)

    if hasattr(ax, "set_box_aspect"):
        ax.set_box_aspect((
            abs(xlim[1] - xlim[0]),
            abs(ylim[1] - ylim[0]),
            abs(zlim[1] - zlim[0])
        ))


def maximize_figure_window(fig, enabled=True):
    """Warum: Diese Funktion trennt den Arbeitsschritt `maximize figure window` klar vom restlichen Ablauf von Matplotlib-Visualisierung der Wirkflaechen.
    Was: Kapselt die Logik fuer maximize figure window, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    if not enabled:
        return

    manager = plt.get_current_fig_manager()
    window = getattr(manager, "window", None)

    if window is None:
        return

    try:
        window.state("zoomed")
    except Exception:
        try:
            window.showMaximized()
        except Exception:
            pass


def use_large_3d_axes(fig, ax, ax_position=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `use large 3d axes` klar vom restlichen Ablauf von Matplotlib-Visualisierung der Wirkflaechen.
    Was: Kapselt die Logik fuer use large 3d axes, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    fig.subplots_adjust(left=0.00, right=1.00, bottom=0.00, top=1.00)
    if ax_position is not None:
        ax.set_position(ax_position)
