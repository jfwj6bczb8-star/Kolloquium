import numpy as np
import pandas as pd


def safe_value(value, default=0.0):
    """Warum: Diese Funktion trennt den Arbeitsschritt `safe value` klar vom restlichen Ablauf von geometrische Hilfsrechnungen fuer Wirkflaechen.
    Was: Kapselt die Logik fuer safe value, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    if pd.isna(value):
        return default
    return float(value)


def rotation_matrix(alpha=0, beta=0, gamma=0):
    """Warum: Diese Funktion trennt den Arbeitsschritt `rotation matrix` klar vom restlichen Ablauf von geometrische Hilfsrechnungen fuer Wirkflaechen.
    Was: Kapselt die Logik fuer rotation matrix, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    alpha = safe_value(alpha)
    beta = safe_value(beta)
    gamma = safe_value(gamma)

    rx = np.array([
        [1, 0, 0],
        [0, np.cos(alpha), -np.sin(alpha)],
        [0, np.sin(alpha), np.cos(alpha)]
    ])

    ry = np.array([
        [np.cos(beta), 0, np.sin(beta)],
        [0, 1, 0],
        [-np.sin(beta), 0, np.cos(beta)]
    ])

    rz = np.array([
        [np.cos(gamma), -np.sin(gamma), 0],
        [np.sin(gamma), np.cos(gamma), 0],
        [0, 0, 1]
    ])

    return rz @ ry @ rx


def transform_points(points, center, rotation):
    """Warum: Diese Funktion trennt den Arbeitsschritt `transform points` klar vom restlichen Ablauf von geometrische Hilfsrechnungen fuer Wirkflaechen.
    Was: Kapselt die Logik fuer transform points, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    return points @ rotation.T + np.array(center)


def get_center(row):
    """Warum: Diese Funktion trennt den Arbeitsschritt `get center` klar vom restlichen Ablauf von geometrische Hilfsrechnungen fuer Wirkflaechen.
    Was: Gibt eine abgeleitete Information in kompakter Form zurueck.
    """
    return row["11_x"], row["12_y"], row["13_z"]


def get_rotation(row):
    """Warum: Diese Funktion trennt den Arbeitsschritt `get rotation` klar vom restlichen Ablauf von geometrische Hilfsrechnungen fuer Wirkflaechen.
    Was: Gibt eine abgeleitete Information in kompakter Form zurueck.
    """
    return rotation_matrix(row["alpha"], row["beta"], row["gamma"])


def get_rect_size(row):
    """Warum: Diese Funktion trennt den Arbeitsschritt `get rect size` klar vom restlichen Ablauf von geometrische Hilfsrechnungen fuer Wirkflaechen.
    Was: Gibt eine abgeleitete Information in kompakter Form zurueck.
    """
    a = row["A"]
    b = row["B"]

    if pd.isna(a):
        a = row["Diameter"]
    if pd.isna(b):
        b = row["diameter"]

    return a, b
