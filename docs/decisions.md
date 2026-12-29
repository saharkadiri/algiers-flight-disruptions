# Decisions

Source: section 2 of [project_plan.pdf](project_plan.pdf). Everyone uses the same definitions.
Record every later change in the log at the end of this file.

**Main rule:** a prediction is made at midnight before the flight day, using only what was known at that moment.

## Definitions

| Topic | Decision |
|---|---|
| Main file | `csv/data.csv` (here `data/raw/csv/data.csv`), every column read as text. The teacher's `train.csv` and `test.csv` are not used. |
| Outcome | **Completed** = ONB, OFB, LAN. **Cancelled** = DX. **Unknown** = SCT, BST, GCL. DEL stays apart: it is a delay whose ending was never recorded. |
| Unknown and DEL | Never predicted, and left out of both models. They are counted and explained in the data quality section. |
| Late arrival | A completed arrival that lands **30 minutes or more** after its usual time, for flights usually landing before 22h. |
| Usual time | Median time of the same flight on the same weekday, within 35 days, from at least 3 other flights. As a model input, use the previous 35 days only. |
| Bad days | The 45 days with more than 30% SCT are left out of rates and models. |
| Never a model input | Recorded operation time, status code, terminal, the return flight's status, `days_diff`. |
| Main score | Average precision (area under the precision-recall curve). Accuracy is only shown for information. |

## The split by date (recommendations 7 and 8)

**Status: open.** We are waiting for the teacher to say whether 2024 may be used (section 8, question 1).
Until then, both versions stay valid and the dates must be a setting in the code, not fixed values.

All dates are inclusive. The counts are the plan's numbers, to be reproduced by our own code.

### Version A: 2024 is allowed

| Set | Dates | Cancellation: rows / cancelled | Late: rows / late |
|---|---|---|---|
| Train | 29 Dec 2021 to 31 Mar 2024 | 85,139 / 2,141 | 38,184 / 7,386 |
| Validation | 1 Apr to 30 Jun 2024 | 18,168 / 492 | 8,319 / 1,479 |
| Test, used once | 1 Jul to 3 Dec 2024 | 26,687 / 849 | 12,354 / 2,474 |

October 2024 alone holds 449 of the 849 cancelled flights in the test period.
Report the test scores by month as well as in total.

### Version B: only 2021 to 2023

| Set | Dates | Cancellation: rows / cancelled | Late: rows / late |
|---|---|---|---|
| Train | 29 Dec 2021 to 31 Dec 2022 | 49,379 / 1,003 | 22,854 / 4,362 |
| Validation | 1 Jan to 28 Feb 2023 | 10,780 / 415 | 4,813 / 871 |
| Test, used once | 1 Mar to 31 Dec 2023 | 11,662 / 330 | 4,929 / 1,028 |

### Test set

The test set is used once, on 8 January 2027, and never before.

## Change log

| Date | Change | Reason | Decided by |
|---|---|---|---|
| | | | |
