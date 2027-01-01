# XML and Airport Traffic Exploration

## 1. Introduction

This report presents the XML and traffic analysis for the Algiers Airport Flights project. The project uses data supplied for flights arriving at or leaving Algiers (ALG) to study airport activity and disruption-related outcomes. The information comes from a CSV table of flight records and from XML snapshots that may contain repeated observations of individual flight legs.

The analysis has two main objectives. The first is to understand the structure and information stored in the XML snapshots, including flight identifiers, public statuses, snapshot times, operation times, and operation qualifiers. The second is to describe airport traffic patterns in data that are eligible for pre-test exploration. In accordance with the project schedule, traffic is studied only from 29 December 2021 to 30 June 2024, while the period from 1 July to 3 December 2024 remains protected.

## 2. Data Description

The main dataset is `data/raw/csv/data.csv`. It contains 157,718 rows and 9 columns. Each row is presented as one flight record arriving at or leaving Algiers. The table uses text types for loading, preserving flight numbers such as `000` and other identifiers that could otherwise lose leading characters. The CSV date range is 29 December 2021 to 5 December 2024.

The CSV fields used in this analysis are `operationtime`, `airline`, `flightnumber`, `departureairport`, `arrivalairport`, `aircraftterminal`, `departureorarrival`, and `origindate`. `CodeContext` contains the status code for the CSV record. The data dictionary defines `operationtime` as local recorded operation time, not scheduled time, and the project does not use it as a model input.

The XML collection contains 5,856 files. All files were found to have the IATA AIDX root tag and namespace `http://www.iata.org/IATA/2007/00`, and all identify version `14.1`. The collection has no XML parse errors. The first snapshot in the collection is dated 3 December 2024 at 17:56:14, and the last is dated 4 December 2024 at 14:17:16.

A CSV row and an XML snapshot represent different kinds of observation. A CSV row is a single record in a historical flight table, while an XML snapshot is a time-stamped response containing one or more flight-leg observations. Repeated XML files may therefore show later snapshots of the same leg, whereas a CSV row is not itself a sequence of observations.

## 3. XML Analysis

### 3.1 XML structure and information extraction

The XML root is `IATA_AIDX_FlightLegRS`. Its namespace is `http://www.iata.org/IATA/2007/00`, and the root attribute `TimeStamp` records the moment at which the snapshot was created. The notebook also inspects `Version`, which is `14.1` for all 5,856 files.

Each flight observation is contained in a `FlightLeg` element. `LegIdentifier` contains the fields used to identify the flight leg: airline code, flight number, departure airport, arrival airport, and origin date. `LegData` contains the public status, operation times, operation qualifiers, terminal resources, and other flight-leg information.

Extraction produced 5,856 usable flight-leg rows, one from each XML file, and every file contained a usable `FlightLeg`. No snapshot required deletion or modification of the XML source. Missing or malformed fields are handled by returning a missing value instead of assuming that the field exists.

### 3.2 Flight statuses and operation times

The relevant XML public-status field is `PublicStatus`. Operation times are stored as `OperationTime` elements and may include an `OperationQualifier` such as the qualifier used to describe the type or meaning of the operation time. The XML snapshot collection is concentrated in the protected test period. Consequently, the notebook does not summarize public-status counts or operation-qualifier counts for this report.

It is important to distinguish the XML snapshot timestamp from the flight operation time. The snapshot timestamp is metadata indicating when a snapshot was generated. The operation time is a time associated with the flight itself. Under the project convention, XML values ending in `Z` are treated as local time; the `Z` suffix does not trigger conversion to UTC for this analysis.

This distinction prevents the snapshot timestamp from being interpreted as the time of departure or arrival. Similarly, an operation qualifier is descriptive information about an operation time and is not a substitute for the public status.

### 3.3 Investigation of DEL status changes

DEL is defined in the project as a delay for which no final ending was recorded. It is therefore necessary to ask whether XML snapshots show a delay changing to another public status rather than assuming that CSV DEL records retain their final status.

The notebook design matches repeated XML snapshots using all documented flight-leg fields: airline, flight number, departure airport, arrival airport, and origin date. The snapshots are then ordered by the XML `TimeStamp`. This method avoids assuming that a flight number by itself identifies the same flight, because the same number may appear with different airports or origin dates.

Because the XML collection lies within or covers the protected test period, the status-transition investigation is disabled before 8 January 2027. As a result, no status counts, repeated-flight key counts, ambiguous-match counts, or DEL-to-other-status transitions can be reported for the present analysis. The notebook does not present such evidence and does not infer that every CSV DEL is overwritten.

This result establishes that the XML structure is available for later chronological comparison, but it does not establish whether DEL has usually been overwritten by a later status in the CSV. A future permitted investigation would need to show matched XML transitions first and would still need to compare those transitions with the CSV through documented fields before making a conclusion about CSV DEL records.

## 4. Airport Traffic Exploration

Traffic analysis uses 117,960 raw CSV rows whose `origindate` is before 1 July 2024. The resulting eligible date range is 29 December 2021 to 30 June 2024. The 1 July to 3 December 2024 test period is excluded. These figures and tables describe raw traffic, not cleaned traffic, and do not remove fake rows or placeholder airport values already identified in data-quality analysis.

### 4.1 Traffic by hour

**Figure 1. Flights by hour, 29 December 2021 to 30 June 2024.** This bar chart is generated by the hourly traffic code in [notebooks/01b_xml_exploration.ipynb](../notebooks/01b_xml_exploration.ipynb) and is displayed inline in that notebook.

The largest hourly counts occur at 10:00 and 15:00. The exact results are 8,690 flights at 10:00 and 8,897 flights at 15:00. High values also occur at 09:00 with 8,399 flights, 16:00 with 8,164, and 17:00 with 8,227. The low end includes 03:00 with 591 flights and 02:00 with 510 flights.

This pattern indicates that the main pre-test traffic is concentrated during the morning and afternoon. The interpretation is descriptive: the chart does not, by itself, show demand, delay risk, or capacity pressure. It also uses local `operationtime` values, consistent with the project convention.

### 4.2 Traffic by weekday

**Figure 2. Flights by weekday, 29 December 2021 to 30 June 2024.** This bar chart is generated by the weekday traffic code in [notebooks/01b_xml_exploration.ipynb](../notebooks/01b_xml_exploration.ipynb) and is displayed inline in that notebook.

Weekday counts are relatively close to one another. Thursday has the largest count, 17,351 flights. Tuesday follows with 17,090, Saturday with 17,144, and Monday with 17,052. Wednesday has the smallest count at 15,612; Friday and Sunday have 16,864 and 16,847 respectively.

The difference between the largest and smallest weekday counts is 1,739 flights. This is a meaningful variation in raw totals, but it should not be interpreted as a stable weekly schedule because the period contains missing days and unequal calendar coverage. The result is therefore useful for describing the observed distribution, not for proving a regular weekday seasonality.

### 4.3 Traffic by month

**Figure 3. Flights by month, 29 December 2021 to 30 June 2024.** This bar chart is generated by the monthly traffic code in [notebooks/01b_xml_exploration.ipynb](../notebooks/01b_xml_exploration.ipynb) and is displayed inline in that notebook.

Within the main 2022–2024 coverage, June 2024 has the largest raw monthly count at 7,299 flights. May 2024 has 7,269 and March 2024 has 7,084. December 2022 has 6,333 flights and January 2023 has 6,465. The chart also reveals an interrupted 2023 record: only 1,054 flights are assigned to May, 236 to September, and 161 to December, which corresponds with the known gaps and incomplete monthly coverage.

Two small values outside the normal eligible-origin-date pattern appear because the chart derives the month from `operation_dt`: 1 flight is assigned to June 2002 and 1 to July 2024. These are consistent with date anomalies in the raw data and should not be interpreted as normal traffic. The monthly chart is therefore descriptive rather than evidence of a clean seasonal trend.

### 4.4 Traffic by airline

**Figure 4. Flights by airline, 29 December 2021 to 30 June 2024.** This horizontal bar chart is generated by the airline traffic code in [notebooks/01b_xml_exploration.ipynb](../notebooks/01b_xml_exploration.ipynb) and is displayed inline in that notebook.

Air Algérie (`AH`) is the dominant operator, with 75,551 flights, or approximately 64.0% of the 117,960 eligible rows. The next largest airlines are SF with 12,810 flights, AF with 5,882, TO with 4,344, and 5O with 3,088. The remaining airlines in the leading twelve are TK with 2,820 flights, VY with 1,773, TU with 1,438, AZ with 1,289, SV with 1,176, LH with 1,142, and MS with 1,093.

The airline distribution is strongly concentrated. This means that airport-wide averages primarily describe the activity of Air Algérie. It does not establish that any airline has higher or lower reliability; status outcomes and service quality require separate, appropriately controlled analysis.

### 4.5 Traffic by route

**Figure 5. Top 15 routes, 29 December 2021 to 30 June 2024.** This horizontal bar chart is generated by the route traffic code in [notebooks/01b_xml_exploration.ipynb](../notebooks/01b_xml_exploration.ipynb) and is displayed inline in that notebook.

The most frequent route pair is ALG-CDG with 5,299 flights, followed by CDG-ALG with 5,286. ORY-ALG and ALG-ORY follow with 4,295 and 4,285 flights. Domestic and regional pairs also have high counts: ALG-CZL has 3,624 flights, CZL-ALG 3,598, ALG-ORN 3,506, and ORN-ALG 3,500. HME-ALG and ALG-HME have 3,122 and 2,900, while Istanbul has 2,777 flights in each direction.

Routes are shown as departure-airport to arrival-airport pairs. Separate counts for the two directions make the chart sensitive to the direction field and reveal that many major connections operate in both directions. These counts are raw observations and may include the placeholder or abnormal airport values identified by the quality notebook.

### 4.6 Traffic by terminal

**Figure 6. Flights by terminal, 29 December 2021 to 30 June 2024.** This bar chart is generated by the terminal traffic code in [notebooks/01b_xml_exploration.ipynb](../notebooks/01b_xml_exploration.ipynb) and is displayed inline in that notebook.

Terminal 1 has 58,910 flights and terminal 4 has 56,220. Together they account for 115,130 flights, or approximately 97.6% of the eligible traffic. Terminal 0 has 1,323 flights. Terminal 2 and terminal 3 have 1,142 and 266 flights respectively. Letter and symbol values account for a small remainder.

Under the project cleaning decision, terminal 0 and every letter or `.` value are to become `unassigned` during cleaning. They have not been cleaned in this traffic exploration. The raw terminal comparison therefore does not treat the documented cleaning rule as already completed.

**Figure 7. Distribution of operation hour by terminal, pre-test period.** This boxplot is generated from the hourly and terminal fields in [notebooks/01b_xml_exploration.ipynb](../notebooks/01b_xml_exploration.ipynb) and is displayed inline in that notebook. The common terminal values cover the full range from 0:00 to 23:00. Terminals 1 and 4 have median hours of 14:00, with similar interquartile ranges. Terminal 0 has a median of 13:00, and terminal 2 has a median of 15:00.

The boxplot describes variation in recorded operation hour across raw terminal categories. It does not establish a causal link between terminal and time of operation. Terminal is also a documented field that must not be used as a model input.

## 5. Discussion

The XML and traffic analyses answer complementary questions. XML inspection confirms that the collection has a consistent IATA AIDX structure and enough identifier fields to support a chronological comparison of flight-leg snapshots. It also confirms that a snapshot timestamp is not the flight operation time. However, the protected-period restriction prevents this report from making claims about XML statuses or DEL transitions.

The traffic results show both concentration and seasonal or calendar limitations. Activity is highest at 10:00 and 15:00, and weekday totals are broadly close except for a 1,739-flight difference between the busiest and least busy weekday. The route and airline tables show strong concentration: Air Algérie supplies about 64.0% of eligible rows, and ALG-CDG or CDG-ALG is the leading direction pair. Terminal 1 and terminal 4 also dominate the raw distribution.

The airport traffic findings should be read together with the project data-quality work. The quality notebook has already identified missing periods, suspicious or fake rows, date discrepancies, placeholder airports, and large concentrations of SCT and DEL records. Those issues make raw counts less suitable for precise seasonal comparisons than cleaned or exposure-adjusted counts.

The main limitations are temporal coverage and data incompleteness. The XML snapshot set is concentrated in 3–4 December 2024 and is not a continuous historical record. The snapshot investigation is therefore blocked by the test-period restriction and also limited by the fact that no CSV-XML comparison is made in this notebook. The traffic analysis is based on raw values, uses `operationtime` for hourly, weekday, and monthly chart derivation, and includes malformed dates and uncleaned terminal values.

The project also distinguishes DEL from status codes such as SCT and DX. DEL does not have a recorded ending, while SCT is unknown rather than a final successful outcome and DX is cancellation. Those distinctions are not modified or replaced in this report.

## 6. Conclusion

This analysis established that 5,856 XML files share the IATA AIDX namespace and version 14.1 and that all yield a usable `FlightLeg`. The extraction process identified flight-leg identifiers, public-status fields, snapshot timestamps, operation times, qualifiers, and terminal resources. It also clearly separated the snapshot timestamp from the operation time and preserved the project rule that XML `Z` values remain local time.

The DEL investigation cannot establish a status-transition pattern in the current report because the relevant XML outcomes fall within the protected test period. The code provides a matching framework based on airline, flight number, both airports, and origin date, but it provides no permitted evidence that CSV DEL values are overwritten.

Traffic exploration for 29 December 2021 to 30 June 2024 found 117,960 eligible raw rows. Hour 15:00 had the largest count at 8,897, followed by hour 10:00 at 8,690. Thursday was the busiest weekday at 17,351 flights. June 2024 was the largest clearly normal month at 7,299 flights, subject to missing-calendar limitations. Air Algérie operated 75,551 eligible flights, and terminals 1 and 4 held nearly 97.6% of the raw eligible traffic.

The analysis is limited by incomplete XML coverage, protected-period restrictions, raw rather than cleaned CSV values, missing days, and date anomalies. Future permitted work should investigate matched XML status transitions after 8 January 2027, compare them with documented CSV fields, and combine traffic findings with cleaning and exposure measures.
