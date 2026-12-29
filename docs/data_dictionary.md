# Data dictionary: data.csv

File: `data/raw/csv/data.csv`, 157,718 rows and 9 columns. One row is one flight arriving at or leaving Algiers (ALG).

Meanings come from `data/raw/DataReadme.md` and `data/raw/CodeContextDescription.md`.
"Observed" columns and notes were measured on the raw file, before any cleaning.

**Read every column as text.** Otherwise flight numbers such as `000` lose their zeros.
In pandas: `pd.read_csv(path, dtype=str, keep_default_na=False)`.

## Columns

| # | Column | Meaning | Type after conversion | Format or unit | Example | Observed |
|---|---|---|---|---|---|---|
| 1 | `operationtime` | Time of the operation (departure or arrival) | Date and time | `YYYY-MM-DD HH:MM:SS`, local time | `2021-12-29 16:49:00` | 117,125 values |
| 2 | `airline` | Code of the airline operating the flight | Category | Two characters, e.g. `AH` = Air Algérie | `AH` | 43 values; `KLJ` and `TLJ` have three characters |
| 3 | `flightnumber` | Number given to the flight by the airline | Text (identifier) | 1 to 7 characters, sometimes ending in a letter | `1011` | 2,447 values |
| 4 | `departureairport` | Code of the departure airport | Category | Usually three letters | `ORY` | 158 values |
| 5 | `arrivalairport` | Code of the arrival airport | Category | Usually three letters | `ALG` | 163 values |
| 6 | `aircraftterminal` | Terminal at the departure or arrival airport | Category, not a number | One character | `4` | 12 values |
| 7 | `departureorarrival` | Whether the row is a departure or an arrival | Category | `Departure` or `Arrival` | `Arrival` | 78,971 departures, 78,747 arrivals |
| 8 | `origindate` | Date the flight originates | Date | `YYYY-MM-DD` | `2021-12-29` | 813 dates, 2021-12-29 to 2024-12-05 |
| 9 | `CodeContext` | Status code of the flight | Category | Two or three letters, see below | `ONB` | 8 values |

No cell is empty in any column.

## Status codes in data.csv

The outcome group comes from [decisions.md](decisions.md).

| Code | Meaning | Outcome group | Rows |
|---|---|---|---|
| ONB | Arrived (on-block): the aircraft reached its parking position | Completed | 65,543 |
| OFB | Departed (off-block): the aircraft left its parking position | Completed | 64,140 |
| LAN | Landed on the runway at destination | Completed | 211 |
| DX | Cancelled | Cancelled | 3,542 |
| SCT | Scheduled, "on time" | Unknown | 17,639 |
| BST | Boarding | Unknown | 591 |
| GCL | Gate closed | Unknown | 418 |
| DEL | Delayed beyond the scheduled time | Apart: ending never recorded | 5,634 |

SCT means "on time" in the source description, but it is not a final status. We do not count it as a completed flight.

The source also describes eight codes that never appear in data.csv: BEN (final boarding), FCL (flight closed),
THM (in range), TEN (approach), EAR (early), DV (diverted), RT (reroute), GRT (ground return).

## Points to know

- **Times are local**, even where the XML says UTC (a `Z` at the end of the time). Source: project plan, phase 2.
- **`operationtime` is the recorded time, not a scheduled time.** It is never a model input.
- **`aircraftterminal`**: `4` (78,932 rows) and `1` (75,577) cover most flights. `0` (1,573 rows) contains 855 of the 3,542
  cancelled flights. It may mean "no terminal assigned"; this is not documented and must be checked. Other values: `2`, `3`, `W`, `F`, `O`, `w`, `J`, `j`, `.`.
  The terminal is never a model input.
- **Airport names that are not three-letter codes:** `RHOUD`, `Rhoude`, `KRECHBA`, `TINFOUYET`, and `TEST` (81 rows, not real flights).
- **Dates that disagree:** in 5 rows, `operationtime` and `origindate` are more than one day apart. Three of them are clear
  date errors: 2 rows with `operationtime` on 2023-02-01 and `origindate` 2023-03-01, and 1 row dated 2002 instead of 2024.
- **After 3 December 2024:** 454 rows have an `origindate` of 4 or 5 December 2024, outside every split in decisions.md.

These points are described here only. Nothing has been cleaned.
