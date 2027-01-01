"""Usual time, planned traffic and late label, from flights_clean.csv.

Definitions are in docs/decisions.md. Each function returns one column with the index of the table.
"""

import pandas as pd

SAME_FLIGHT = ["airline", "flight_digits", "other_airport", "departureorarrival"]
WINDOW_DAYS = 35
MIN_FLIGHTS = 3
LATE_MINUTES = 30
LAST_LABEL_HOUR = 22


def load_clean(path):
    """Read flights_clean.csv with every column as text."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def minutes_of_day(df):
    """operationtime_clean in minutes since the start of origindate (negative: the day before)."""
    start = pd.to_datetime(df["origindate"], format="%Y-%m-%d")
    time = pd.to_datetime(df["operationtime_clean"], format="%Y-%m-%d %H:%M:%S")
    return ((time - start).dt.total_seconds() / 60).rename("minutes")


def _median_at_lags(rows, flights, lags):
    """Median minutes of the same flight, 'lag' days before each row (a negative lag is after).

    The flight itself never counts. Rows with fewer than MIN_FLIGHTS flights are left out.
    """
    others = flights.rename(columns={"row": "other_row"})
    pairs = []
    for lag in lags:
        wanted = rows[["row", "flight", "day"]].assign(day=rows["day"] - lag)
        pairs.append(wanted.merge(others, on=["flight", "day"])[["row", "other_row", "minutes"]])
    pairs = pd.concat(pairs)
    pairs = pairs[pairs["row"] != pairs["other_row"]]
    result = pairs.groupby("row")["minutes"].agg(["size", "median"])
    return result.loc[result["size"] >= MIN_FLIGHTS, "median"]


def usual_time(df, past_only):
    """Usual time in minutes since the start of origindate; empty when there are too few flights.

    past_only=False: same weekday, 35 days before to 35 days after. Only to build the label.
    past_only=True: same weekday, 35 days before, then all weekdays if there are fewer than 3 flights.
    """
    flights = pd.DataFrame(
        {
            "row": range(len(df)),
            "flight": df.groupby(SAME_FLIGHT).ngroup().to_numpy(),
            "day": (pd.to_datetime(df["origindate"]) - pd.Timestamp("2000-01-01")).dt.days.to_numpy(),
            "minutes": minutes_of_day(df).to_numpy(),
        }
    )
    if past_only:
        found = _median_at_lags(flights, flights, range(7, WINDOW_DAYS + 1, 7))
        missing = flights[~flights["row"].isin(found.index)]
        found = pd.concat([found, _median_at_lags(missing, flights, range(1, WINDOW_DAYS + 1))])
    else:
        found = _median_at_lags(flights, flights, range(-WINDOW_DAYS, WINDOW_DAYS + 1, 7))
    return pd.Series(found.reindex(flights["row"]).to_numpy(), index=df.index, name="usual_time")


def usual_hour(usual):
    """Clock hour of the usual time, 0 to 23."""
    return (usual // 60 % 24).rename("usual_hour")


def planned_traffic(df, past=None):
    """Flights with the same origindate and usual hour, both directions. Empty without a usual time.

    past is usual_time(df, past_only=True), if it is already calculated.
    """
    past = usual_time(df, past_only=True) if past is None else past
    hour = usual_hour(past)
    return hour.groupby([df["origindate"], hour]).transform("size").rename("planned_traffic")


def late_label(df, usual=None):
    """True (late), False (not late), or empty when the flight has no label.

    With a label: completed arrivals (ONB, LAN), no bad day, usual hour before 22h.
    usual is usual_time(df, past_only=False), if it is already calculated.
    """
    usual = usual_time(df, past_only=False) if usual is None else usual
    has_label = (
        (df["departureorarrival"] == "Arrival")
        & df["CodeContext"].isin(["ONB", "LAN"])
        & (df["is_bad_day"] != "True")
        & (usual_hour(usual) < LAST_LABEL_HOUR)
    )
    late = (minutes_of_day(df) - usual >= LATE_MINUTES).astype("boolean")
    return late.where(has_label).rename("late")
