import pandas as pd


NUMERIC_SURFACE_COLUMNS = [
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


def sheet_exists(path, sheet_name):
    """Warum: Diese Funktion trennt den Arbeitsschritt `sheet exists` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Kapselt die Logik fuer sheet exists, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    workbook = pd.ExcelFile(path)
    return sheet_name in workbook.sheet_names


def validate_input_sheets(path, required_sheets):
    """Warum: Diese Funktion trennt den Arbeitsschritt `validate input sheets` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Prueft Eingaben auf die Voraussetzungen des folgenden Pipeline-Schritts.
    """
    workbook = pd.ExcelFile(path)
    missing_sheets = [
        sheet_name
        for sheet_name in required_sheets
        if sheet_name not in workbook.sheet_names
    ]

    if missing_sheets:
        raise ValueError(
            "Fehlende Sheets in "
            f"{path}: {', '.join(missing_sheets)}"
        )


def normalize_numeric_columns(df, numeric_cols=NUMERIC_SURFACE_COLUMNS):
    """Warum: Diese Funktion trennt den Arbeitsschritt `normalize numeric columns` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Vereinheitlicht Schreibweisen, Typen oder Einheiten der Eingabedaten.
    """
    df = df.copy()

    for col in numeric_cols:
        if col not in df.columns:
            continue

        normalized_values = (
            df[col]
            .astype(str)
            .str.replace(",", ".", regex=False)
            .str.strip()
        )
        normalized_values = normalized_values.mask(
            normalized_values.isin(["", "nan", "None"])
        )
        df[col] = pd.to_numeric(normalized_values, errors="coerce")

    return df


def normalize_type_column(df):
    """Warum: Diese Funktion trennt den Arbeitsschritt `normalize type column` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Vereinheitlicht Schreibweisen, Typen oder Einheiten der Eingabedaten.
    """
    df = df.copy()

    if "Type_norm" not in df.columns and "Type" in df.columns:
        df["Type_norm"] = df["Type"].fillna("").str.lower().str.strip()
    elif "Type_norm" in df.columns:
        df["Type_norm"] = df["Type_norm"].fillna("").str.lower().str.strip()

    return df


def scale_size_columns_to_mm(df):
    """Warum: Diese Funktion trennt den Arbeitsschritt `scale size columns to mm` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Kapselt die Logik fuer scale size columns to mm, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    df = df.copy()

    for col in SIZE_COLUMNS:
        if col in df.columns:
            df[col] = df[col] * 1000.0

    return df


def add_element_ids(df):
    """Warum: Diese Funktion trennt den Arbeitsschritt `add element ids` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Kapselt die Logik fuer add element ids, damit der Ablauf lesbar und wiederverwendbar bleibt.
    """
    df = df.copy()
    df["Element_ID"] = [
        f"{i + 1:03d}_{as_id}"
        for i, as_id in enumerate(df["01_AS_ID"])
    ]
    return df


def build_exclusion_mask(df, rules):
    """Warum: Diese Funktion trennt den Arbeitsschritt `build exclusion mask` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Erzeugt aus vorbereiteten Eingaben eine abgeleitete Struktur fuer den naechsten Schritt.
    """
    mask = pd.Series(False, index=df.index)

    for rule in rules:
        if "all" in rule:
            rule_mask = pd.Series(True, index=df.index)
            for sub_rule in rule["all"]:
                rule_mask &= build_exclusion_mask(df, [sub_rule])
            mask |= rule_mask
            continue

        column = rule.get("column")
        values = rule.get("values", [])
        contains = bool(rule.get("contains", False))

        if not column or column not in df.columns or not values:
            continue

        series = df[column].fillna("").astype(str).str.strip()
        normalized_values = [
            str(value).strip()
            for value in values
        ]

        if contains:
            rule_mask = pd.Series(False, index=df.index)
            for value in normalized_values:
                rule_mask |= series.str.contains(value, case=False, regex=False, na=False)
        else:
            rule_mask = series.isin(normalized_values)

        mask |= rule_mask

    return mask


def exclude_surfaces(df, rules, enabled=True, print_summary=True):
    """Warum: Diese Funktion trennt den Arbeitsschritt `exclude surfaces` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Entfernt oder markiert Elemente, die fachlich nicht in die aktive Matrix gehoeren.
    """
    empty_excluded = pd.DataFrame()

    if not enabled:
        return df, empty_excluded

    mask = build_exclusion_mask(df, rules)
    excluded_count = int(mask.sum())

    if excluded_count == 0:
        if print_summary:
            print("Flaechenfilter aktiv: keine Flaechen ausgeschlossen.")
        return df, empty_excluded

    if print_summary:
        print(f"Flaechenfilter aktiv: {excluded_count} Flaechen ausgeschlossen.")
        if "Name" in df.columns:
            print(df.loc[mask, ["Name"]].to_string(index=True))

    excluded_df = df.loc[mask].reset_index(drop=True)
    filtered_df = df.loc[~mask].reset_index(drop=True)
    return filtered_df, excluded_df


def read_surface_table(
    path,
    sheet_name=0,
    scale_to_mm=True,
    add_ids=False,
    exclude_rules=None,
    exclude_enabled=True,
    print_exclusion_summary=True,
    return_excluded=False,
):
    """Warum: Diese Funktion trennt den Arbeitsschritt `read surface table` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Liest Eingabedaten ein und bringt sie in die erwartete Tabellenstruktur.
    """
    df = pd.read_excel(path, sheet_name=sheet_name, dtype=str)
    df.columns = [c.strip() for c in df.columns]

    df = normalize_numeric_columns(df)
    df = normalize_type_column(df)

    if scale_to_mm:
        df = scale_size_columns_to_mm(df)

    if add_ids:
        df = add_element_ids(df)

    excluded_df = pd.DataFrame()
    if exclude_rules is not None:
        df, excluded_df = exclude_surfaces(
            df,
            exclude_rules,
            enabled=exclude_enabled,
            print_summary=print_exclusion_summary,
        )

    if return_excluded:
        return df, excluded_df

    return df


def read_surface_list(path, sheet_name="Eingangsdaten"):
    """Warum: Diese Funktion trennt den Arbeitsschritt `read surface list` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Liest Eingabedaten ein und bringt sie in die erwartete Tabellenstruktur.
    """
    return read_surface_table(
        path,
        sheet_name=sheet_name,
        scale_to_mm=False,
        add_ids=False,
        exclude_rules=None,
    )


def read_matrix(path, sheet_name, fillna=None):
    """Warum: Diese Funktion trennt den Arbeitsschritt `read matrix` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Liest Eingabedaten ein und bringt sie in die erwartete Tabellenstruktur.
    """
    matrix_df = pd.read_excel(
        path,
        sheet_name=sheet_name,
        header=0,
        index_col=None
    )

    matrix_df = matrix_df.replace(",", ".", regex=True)
    matrix_df = matrix_df.apply(pd.to_numeric, errors="coerce")

    if fillna is not None:
        matrix_df = matrix_df.fillna(fillna)

    return matrix_df


def read_main_matrix(path, sheet_name="Kombinierte Matrix"):
    """Warum: Diese Funktion trennt den Arbeitsschritt `read main matrix` klar vom restlichen Ablauf von das Einlesen und Normalisieren der Flaechendaten.
    Was: Liest Eingabedaten ein und bringt sie in die erwartete Tabellenstruktur.
    """
    matrix_df = read_matrix(path, sheet_name, fillna=0.0)
    matrix_df.index = matrix_df.columns
    return matrix_df
