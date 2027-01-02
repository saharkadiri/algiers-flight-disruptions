# XML and Airport Traffic Exploration

## Scope and data

The analysis examines flight information in CSV records and IATA AIDX XML snapshots. The collection has 5,856 files, all parsed successfully, each yielding one `FlightLeg`. Traffic uses 114,292 cleaned CSV rows after excluding bad days (`is_bad_day == "True"`) and restricting `origindate` to 29 December 2021–30 June 2024. Weekday and month results are average flights per recorded day.

## XML and DEL findings

The root `TimeStamp` records when an XML snapshot was generated; it differs from a flight's `OperationTime`. Operation times ending in `Z` are treated as local time, following the project convention. For flights originating on or after 4 December 2024 only, the 4,719 XML messages contained these statuses: SCT 3,411; ONB 590; OFB 237; BST 166; GCL 118; DEL 100; LAN 80; DX 17. Observed operation qualifiers were SCL 4,719; ESL 2,642; OB 590; and LBG 339.

Messages were matched by airline, flight number, departure airport, arrival airport, and origin date, then ordered by snapshot time. **26 distinct matched flights had DEL at least once; the last message was still DEL for 3.** The other last statuses were ONB (18), OFB (3), BST (1), and DX (1). No DEL messages lacked matching fields.

For AH 3015 (4 December), SCL remained 03:10 while ESL changed from 03:10 to 09:45 and then 07:25. Later messages reported LAN at 07:23 and ONB at 07:34, with ESL at 07:23. DEL disappeared as the flight progressed to landed and on-block statuses. This example does not show that every CSV DEL is overwritten.

## Traffic findings

The busiest operation hour was 15:00 (8,593 flights), followed by 10:00 (8,416); 02:00 had 497. Per recorded day, Thursday averaged the most flights (186.82) and Wednesday the fewest (164.81). Monthly averages ranged from 97.67 in December 2021 to 242.80 in June 2024, but coverage is interrupted: June–November 2023 had no recorded dates, while May and December 2023 had three and one respectively.

Air Algérie led with 73,197 cleaned flights, compared with SF's 12,425. ALG–CDG and CDG–ALG had 5,137 and 5,131. Terminals 1 and 4 had 57,169 and 54,416 flights, about 97.6% combined, after other raw values were grouped as `unassigned`.

**Figures:** [hour](../outputs/figures/clean_flights_by_hour.png) · [weekday](../outputs/figures/clean_flights_per_day_weekday.png) · [month](../outputs/figures/clean_flights_per_day_month.png) · [airline](../outputs/figures/clean_flights_by_airline.png) · [route](../outputs/figures/clean_flights_by_route.png) · [terminal](../outputs/figures/clean_flights_by_terminal.png) · [operation hour by terminal](../outputs/figures/clean_operation_hour_by_terminal.png)

## Limitations

XML coverage is a short, non-continuous snapshot window; the 26 observed DEL histories cannot be generalized to all flights or CSV DEL records. Traffic comparisons are descriptive and remain sensitive to missing recorded dates, especially the 2023 gaps. They are not reliability estimates or rates adjusted for unrecorded days.
