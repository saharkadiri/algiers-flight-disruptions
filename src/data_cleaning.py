"""Cleaning steps for data.csv.

Each function takes a table and returns a new one. The original columns never change:
corrected values go into new columns. The rules are in docs/decisions.md.
"""

import hashlib

import pandas as pd

import data_audit as audit

AIRPORT_NAMES = {"Rhoude": "RHOUD", "DAE": "UNKNOWN"}
# From the most final status (0) to the least final.
STATUS_ORDER = {"ONB": 0, "OFB": 0, "DX": 0, "LAN": 1, "DEL": 2, "GCL": 3, "BST": 4, "SCT": 5}
REAL_TERMINALS = ["1", "2", "3", "4"]
FLIGHT_KEYS = ["airline", "flight_digits", "departureorarrival", "other_airport", "origindate"]


def file_hash(path):
    """Fingerprint of a file: it changes if one byte of the file changes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def log_step(log, step, before, after, reason):
    """Add one line to the cleaning log."""
    log.append({"step": step, "rows_before": len(before), "rows_after": len(after), "reason": reason})


def correct_dates(df, max_days=2):
    """Where the two dates are more than max_days apart, keep the time and use the date of origindate."""
    df = df.copy()
    wrong = df["days_diff"].abs() > max_days
    time = df["operation_dt"] - df["operation_dt"].dt.normalize()
    df["operation_dt"] = df["operation_dt"].where(~wrong, df["origin_dt"] + time)
    df["days_diff"] = (df["operation_dt"].dt.normalize() - df["origin_dt"]).dt.days
    df["date_corrected"] = wrong
    return df


def remove_fake_rows(df):
    """Leave out TEST, ALG to ALG and placeholder flight numbers."""
    return df[~audit.fake_row_masks(df).any(axis=1)].copy()


def add_flight_columns(df):
    """Add flight_digits, flight_suffix (upper case) and other_airport (names corrected)."""
    df = df.copy()
    df["flight_digits"] = audit.flight_digits(df)
    df["flight_suffix"] = df["flightnumber"].str.replace(r"[^A-Za-z]", "", regex=True).str.upper()
    df["other_airport"] = audit.other_airport(df).replace(AIRPORT_NAMES)
    return df


def usual_airports(df, airport):
    """Where the flight numbers seen with this airport go on the other days."""
    table = pd.DataFrame(
        {
            "airline": df["airline"],
            "number": audit.flight_digits(df),
            "direction": df["departureorarrival"],
            "airport": audit.other_airport(df).replace({"Rhoude": "RHOUD"}),
        }
    )
    keys = ["airline", "number", "direction"]
    is_airport = table["airport"] == airport
    result = table[is_airport].groupby(keys).size().rename(f"rows with {airport}").to_frame()
    others = table[~is_airport].groupby(keys)["airport"]
    result["other rows"] = others.size()
    result["different airports"] = others.nunique()
    result["most frequent"] = others.agg(lambda s: s.value_counts().index[0])
    result["its share (%)"] = others.agg(lambda s: 100 * s.value_counts(normalize=True).iloc[0]).round(1)
    return result


def duplicate_groups(df, max_minutes=30):
    """Number of the group of each row.

    A row joins the group of the previous row of the same flight (FLIGHT_KEYS) when it is
    max_minutes or less after it.
    """
    ordered = df.sort_values("operation_dt", kind="stable")
    minutes = ordered.groupby(FLIGHT_KEYS)["operation_dt"].diff().dt.total_seconds() / 60
    starts_group = ~(minutes <= max_minutes)
    part = starts_group.groupby([ordered[key] for key in FLIGHT_KEYS]).cumsum().rename("part")
    return ordered.groupby(FLIGHT_KEYS + [part]).ngroup().reindex(df.index)


def merge_duplicates(df, max_minutes=30):
    """Keep one row per group: most final status, then no letter, then earliest, then file order."""
    order = pd.DataFrame(
        {
            "group": duplicate_groups(df, max_minutes),
            "status": df["CodeContext"].map(STATUS_ORDER),
            "letter": df["flight_suffix"] != "",
            "time": df["operation_dt"],
        }
    )
    kept = order.sort_values(["status", "letter", "time"], kind="stable").drop_duplicates("group")
    return df.loc[kept.index.sort_values()].copy()


def add_terminal_clean(df):
    """Keep terminals 1 to 4; every other value becomes "unassigned"."""
    df = df.copy()
    terminal = df["aircraftterminal"]
    df["terminal_clean"] = terminal.where(terminal.isin(REAL_TERMINALS), "unassigned")
    return df


def add_bad_day_flag(df):
    """Add is_bad_day: True on the days with more than 30% SCT."""
    df = df.copy()
    df["is_bad_day"] = df["origindate"].isin(audit.bad_days(df).index)
    return df


def save_clean(df, path):
    """Save the original columns, then the new ones. csv_line is the line in data.csv."""
    table = df.rename(columns={"operation_dt": "operationtime_clean"}).drop(columns="origin_dt")
    table.insert(0, "csv_line", table.index + 2)
    table.to_csv(path, index=False, lineterminator="\n", date_format="%Y-%m-%d %H:%M:%S")
