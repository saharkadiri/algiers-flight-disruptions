"""Data quality checks for data.csv.

These functions only read and count. They never clean, fix or delete a row.
Each one takes the table returned by load_flights() and returns a new table.
"""

import matplotlib.pyplot as plt
import pandas as pd

BAR_COLOR = "#2a78d6"
TEXT_COLOR = "#52514e"
GRID_COLOR = "#e4e3df"


def load_flights(path):
    """Read data.csv as text and add parsed dates in new columns.

    A date that cannot be read becomes empty (NaT) instead of raising an error.
    """
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    df["operation_dt"] = pd.to_datetime(
        df["operationtime"], format="%Y-%m-%d %H:%M:%S", errors="coerce"
    )
    df["origin_dt"] = pd.to_datetime(df["origindate"], format="%Y-%m-%d", errors="coerce")
    df["days_diff"] = (df["operation_dt"].dt.normalize() - df["origin_dt"]).dt.days
    return df


def value_table(series):
    """Count and percentage of every value."""
    counts = series.value_counts()
    return pd.DataFrame({"rows": counts, "percent": (100 * counts / len(series)).round(2)})


def missing_days(df):
    """Days without any flight, between the first and the last origindate."""
    all_days = pd.date_range(df["origin_dt"].min(), df["origin_dt"].max())
    return pd.DataFrame({"origindate": all_days[~all_days.isin(df["origin_dt"])]})


def group_gaps(missing):
    """Group consecutive missing days into periods."""
    days = missing["origindate"]
    period = (days.diff().dt.days != 1).cumsum()
    gaps = days.groupby(period).agg(first_day="min", last_day="max", days="size")
    return gaps.reset_index(drop=True)


def flights_per_month(df):
    """Rows per month of origindate. Months without flights are shown as 0."""
    months = df["origin_dt"].dt.to_period("M")
    counts = months.value_counts()
    return counts.reindex(pd.period_range(months.min(), months.max()), fill_value=0).rename("flights")


def fake_row_masks(df):
    """One True/False column per kind of fake row.

    The placeholder group leaves out TEST rows, ALG to ALG rows and flight 5O 444.
    """
    number = df["flightnumber"]
    test = (df["departureairport"] == "TEST") | (df["arrivalairport"] == "TEST")
    same_airport = (df["departureairport"] == "ALG") & (df["arrivalairport"] == "ALG")
    # Only zeros, or one digit repeated 3 times or more (this includes 999, 9999...).
    placeholder = number.str.fullmatch(r"0+") | number.str.fullmatch(r"([0-9])\1{2,}")
    real_444 = (df["airline"] == "5O") & (number == "444")
    return pd.DataFrame(
        {
            "airport TEST": test,
            "ALG to ALG": same_airport,
            "placeholder flight number": placeholder & ~test & ~same_airport & ~real_444,
        }
    )


def suspicious_rows(df, max_days=2):
    """Fake rows and rows with dates too far apart, with the reason.

    csv_line is the line number in data.csv (the header is line 1).
    """
    masks = fake_row_masks(df)
    masks[f"dates more than {max_days} days apart"] = df["days_diff"].abs() > max_days
    selected = masks[masks.any(axis=1)]
    original = [c for c in df.columns if c not in ("operation_dt", "origin_dt")]
    rows = df.loc[selected.index, original].copy()
    rows.insert(0, "csv_line", rows.index + 2)
    rows["reason"] = [
        "; ".join(name for name in masks.columns if row[name]) for _, row in selected.iterrows()
    ]
    return rows


def status_share(df, status, by):
    """Rows, rows with this status, and its share in percent, for each group."""
    table = (df["CodeContext"] == status).groupby(by).agg(flights="size", with_status="sum")
    table["share_percent"] = 100 * table["with_status"] / table["flights"]
    return table.rename(columns={"with_status": status})


def bad_days(df, limit=30):
    """Days with a share of SCT strictly above the limit (in percent)."""
    share = status_share(df, "SCT", df["origindate"])
    return share[share["share_percent"] > limit]


def days_near_gap(days, missing, max_days=2):
    """True for each day that is at most max_days away from a day without flights."""
    days = pd.Series(pd.to_datetime(list(days)), index=list(days))
    return days.apply(lambda day: (missing["origindate"] - day).abs().dt.days.min() <= max_days)


def other_airport(df):
    """The airport that is not Algiers: the destination of a departure, the origin of an arrival."""
    is_departure = df["departureorarrival"] == "Departure"
    return df["arrivalairport"].where(is_departure, df["departureairport"]).rename("other airport")


def flight_digits(df):
    """Flight number without letters and without leading zeros: 0123A becomes 123."""
    return df["flightnumber"].str.replace(r"[^0-9]", "", regex=True).str.lstrip("0").rename("digits")


def hidden_duplicates(df):
    """Rows that share airline, digits, direction, other airport and origindate with another row.

    group is the number of the group. minutes_since_previous is the time since the previous
    row of the same group (empty for the first row).
    """
    keys = [df["airline"], flight_digits(df), df["departureorarrival"], other_airport(df), df["origindate"]]
    table = pd.concat(keys + [df["operation_dt"]], axis=1).sort_values("operation_dt")
    names = [key.name for key in keys]
    table = table[table.duplicated(names, keep=False)]
    groups = table.groupby(names)
    return pd.DataFrame(
        {
            "group": groups.ngroup(),
            "minutes_since_previous": groups["operation_dt"].diff().dt.total_seconds() / 60,
        }
    )


def compare(expected, found):
    """Table expected / found / same?"""
    # dtype=object keeps whole numbers whole next to a decimal such as 63.7.
    table = pd.DataFrame(
        {"expected": pd.Series(expected, dtype=object), "found": pd.Series(found, dtype=object)}
    )
    table["same?"] = (table["expected"] == table["found"]).map({True: "yes", False: "NO"})
    return table


def bar_figure(values, title, xlabel, ylabel, path, label_format=None, width=9):
    """Draw one bar chart, save it, and return the figure."""
    fig, ax = plt.subplots(figsize=(width, 4.2))
    bars = ax.bar([str(i) for i in values.index], values.to_numpy(), color=BAR_COLOR, width=0.75)
    if label_format:
        ax.bar_label(bars, fmt=label_format, padding=2, fontsize=9, color=TEXT_COLOR)
    ax.set_title(title, loc="left", fontsize=12)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", color=GRID_COLOR, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0, colors=TEXT_COLOR)
    if len(values) > 24:
        ax.tick_params(axis="x", rotation=90)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return fig
