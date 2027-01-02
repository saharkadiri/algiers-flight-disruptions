# Decisions

Source: section 2 of the project plan (not in this repository). Everyone uses the same definitions.
Record every later change in the log at the end of this file.

**Main rule:** a prediction is made at midnight before the flight day, using only what was known at that moment.

## Definitions

| Topic | Decision |
|---|---|
| Main file | `data/raw/csv/data.csv`, every column read as text. The teacher's `train.csv` and `test.csv` are not used. |
| Outcome | **Completed** = ONB, OFB, LAN. **Cancelled** = DX. **Unknown** = SCT, BST, GCL. DEL stays apart: it is a delay whose ending was never recorded. |
| Unknown and DEL | Never predicted, and left out of both models. They are counted and explained in the data quality section. |
| Late arrival | A completed arrival that lands **30 minutes or more** after its usual time, for flights usually landing before 22h. |
| Same flight | Same airline, digits of the flight number, other airport and direction. |
| Usual time | Median of `operationtime_clean`, in minutes since the start of origindate, over at least **3 other flights** of the same flight. All rows count, whatever their status. |
| Usual time, to build the label | Same weekday, from 35 days before to 35 days after, without the flight itself. |
| Usual time, as a model input | Same weekday, the 35 days before, without the same day. With fewer than 3 flights, use all weekdays of these 35 days. |
| Usual hour | Clock hour of the usual time, from 0 to 23. A usual time of 23:50 on the day before is hour 23. |
| Planned traffic | Number of flights with the same origindate and the same usual hour (model input version), arrivals and departures together. |
| Bad days | Days with more than 30% SCT, **calculated after cleaning** (45 expected; the raw file gives 44). They are left out of rates and models. |
| Terminal | In cleaning, `0`, every letter and `.` become one value, `unassigned`. `1`, `2`, `3` and `4` do not change. |
| Duplicates | Same airline, digits of the flight number (no letters, no leading zeros), direction, other airport and origindate, **30 minutes or less** after the previous row. Keep one row, with the most final status: ONB, OFB or DX, then LAN, DEL, GCL, BST, SCT. If equal, keep the row without a letter, then the earliest. |
| Airport names | In cleaning, `Rhoude` becomes `RHOUD` and `DAE` becomes `UNKNOWN`. |
| Wrong dates | When `operationtime` and `origindate` are more than 2 days apart (3 rows): keep the time, use the date of `origindate`. |
| Never a model input | Recorded operation time, status code, terminal, the return flight's status, `days_diff`. |
| Main score | Average precision (area under the precision-recall curve). Accuracy is only shown for information. |

## The split by date (recommendations 7 and 8)

**Status: final.** The teacher allowed 2024 on 30 December 2026. In the code, the dates are a setting.

All dates are inclusive. The counts are the plan's numbers, to be reproduced by our own code.

| Set | Dates | Cancellation: rows / cancelled | Late: rows / late |
|---|---|---|---|
| Train | 29 Dec 2021 to 31 Mar 2024 | 85,139 / 2,141 | 38,184 / 7,386 |
| Validation | 1 Apr to 30 Jun 2024 | 18,168 / 492 | 8,319 / 1,479 |
| Test, used once | 1 Jul to 3 Dec 2024 | 26,687 / 849 | 12,354 / 2,474 |

October 2024 alone holds 449 of the 849 cancelled flights in the test period.
Report the test scores by month as well as in total.

### Test set

The test set is used once, on 8 January 2027, and never before. Quality checks and cleaning may use the whole file
(rule 6 of [AGENTS.md](../AGENTS.md)).

## Change log

| Date | Change | Reason | Decided by |
|---|---|---|---|
| 30 Dec 2026 | 2024 is allowed: one split only, the 2021 to 2023 version is removed | Answer to our question | Teacher |
| 30 Dec 2026 | Bad days are calculated after cleaning: 45 instead of 44 | Two TEST rows hide 11 September 2024 (29.8% before, 30.04% after) | Alaa |
| 30 Dec 2026 | Types of days replace route groups in notebook 03 | Route groups only separated domestic, Algerian and foreign flights | Team (project plan) |
| 30 Dec 2026 | Terminal `0`, letters and `.` become `unassigned` | 1,741 rows; meaning not documented, and 54% of terminal 0 is cancelled | Alaa |
| 30 Dec 2026 | Notebook 02 is split into 02a (Alaa), 02b (Lydia) and 02c (Amanda) | One owner per notebook | Alaa |
| 31 Dec 2026 | Duplicates 30 minutes or less apart are merged, keeping the most final status | The same flight is written with and without zeros or a letter; further apart, it can be two real flights | Alaa |
| 31 Dec 2026 | `Rhoude` becomes `RHOUD`, `DAE` becomes `UNKNOWN` | Two spellings of one place (4 rows); the flights to `DAE` (34 rows) have no single usual airport | Alaa |
| 31 Dec 2026 | The 3 wrong dates take the date of `origindate` and keep their time | Typing errors in the month (2 rows) or the year (1 row) | Alaa |
| 1 Jan 2027 | The usual time has two versions: 35 days on both sides for the label, the 35 days before for the models | A model must not use flights that come after the prediction | Alaa |
| 1 Jan 2027 | Planned traffic is the number of flights with the same origindate and usual hour | It uses the usual hour, not the recorded time, which is not known in advance | Alaa |
