# Algiers Airport Flights

Data mining project on flights at Algiers airport (ALG), December 2021 to December 2024.
Team: Alaa, Lydia, Amanda. Dates: 30 December 2026 to 10 January 2027.

We study when and where traffic is heaviest, which flights risk being cancelled, which arrivals risk being late,
which conditions go together with problems, which routes behave alike, and what the airport should change.

## Start here

1. Read [AGENTS.md](AGENTS.md) (rules) and [docs/decisions.md](docs/decisions.md) (shared definitions).
2. Clone the repository (it is private: you must be invited first), then switch to your own branch:

   ```
   git clone https://github.com/saharkadiri/airport-flights.git
   cd airport-flights
   git switch alaa
   ```

   Replace `alaa` with `lydia` or `amanda`.
3. Install the packages, from the project root (Windows PowerShell):

   ```
   python -m venv .venv
   .venv\Scripts\activate
   python -m pip install -r requirements.txt
   ```

4. Unzip the XML files into `data/raw/xml`:

   ```
   Expand-Archive data/raw/xml.zip -DestinationPath data/raw/xml
   ```

   The folder must then contain 5,856 XML files.
5. Start Jupyter with `jupyter lab`.
6. Run the notebooks in order, 01a to 06. Do not run 06 before 8 January 2027.

## Data

Source: flight files supplied by the teacher. `data/raw` is read-only and must contain:

| Path | Content | In git |
|---|---|---|
| `data/raw/csv/data.csv` | Main file: 157,718 rows, 9 columns | Yes |
| `data/raw/xml.zip` | The 5,856 XML files, zipped | Yes |
| `data/raw/xml/` | The same files, unzipped | No, unzip `xml.zip` |
| `data/raw/DataReadme.md` | Description of the fields | Yes |
| `data/raw/CodeContextDescription.md` | Description of the status codes | Yes |

They come from `dataset/`, the original delivery, which is not in git.
`data/processed` and `outputs/models` are not in git either: run the notebooks to rebuild them.
The teacher's `train.csv` and `test.csv` are not used.

## Folders

| Folder | Content |
|---|---|
| `data/raw` | Original data, never changed |
| `data/external` | Holidays and weather |
| `data/processed` | Cleaned data and features |
| `docs` | Plan, decisions, data dictionary |
| `notebooks` | The seven notebooks |
| `src` | Shared functions |
| `outputs` | `figures`, `tables`, `models` |
| `report` | Final report |

## Notebooks

| Notebook | Owner | Content |
|---|---|---|
| `01a_data_quality` | Alaa | Load and describe data.csv, quality checks, missing values |
| `01b_xml_exploration` | Lydia | XML files, exploration of the traffic |
| `02_data_preparation` | Alaa, Lydia, Amanda | Cleaning, labels, features, split |
| `03_rules_and_groups` | Alaa | Association rules and route groups |
| `04_cancellation_model` | Amanda | Baselines, models, tuning, explanation |
| `05_late_arrival_model` | Lydia | Baselines, models, tuning, errors |
| `06_final_evaluation` | Amanda | Single test run, results by month |

## Branches

| Branch | Owner | Notebooks |
|---|---|---|
| `alaa` | Alaa | `01a`, `03`, shared `02` |
| `lydia` | Lydia | `01b`, `05`, shared `02` |
| `amanda` | Amanda | `04`, `06`, shared `02` |
| `main` | Everyone | Finished work only, never a direct commit |

`02_data_preparation` has three owners: agree on who edits it before you open it.

## Reproducibility

- Python 3.15; package versions are in [requirements.txt](requirements.txt).
- Random seed: 42 everywhere.
- Row counts to reach: 157,718 loaded, 157,329 after cleaning, 129,994 for cancellations (3,482 cancelled),
  58,857 for late arrivals (11,339 late).
