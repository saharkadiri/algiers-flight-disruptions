# Flight Disruptions at Algiers Airport: Patterns, Cancellations and Late Arrivals

Data mining project on flights at Algiers airport (ALG), December 2021 to December 2024.
Team: Alaa, Lydia, Amanda. Dates: 30 December 2026 to 10 January 2027.

We study when and where traffic is heaviest, which flights risk being cancelled, which arrivals risk being late,
which conditions go together with problems, which types of days the airport has, and what the airport should change.

## Start here

1. Read [AGENTS.md](AGENTS.md) (rules) and [docs/decisions.md](docs/decisions.md) (shared definitions).
2. Clone the repository, then create a branch for your task (to push, you must be invited as a collaborator):

   ```
   git clone https://github.com/saharkadiri/algiers-flight-disruptions.git
   cd algiers-flight-disruptions
   git switch -c type/short-description
   ```

   Replace `type/short-description` with the name of your task, for example `data/cleaning` (see [Branches](#branches)).
3. Install the packages, from the project root (Windows PowerShell):

   ```
   python -m venv .venv
   .venv\Scripts\activate
   python -m pip install -r requirements.txt
   ```

4. Get the data: it is **not public** and not in this repository. Team members download `data.csv` and `xml.zip`
   from our shared drive (ask Alaa for access) and put them here:

   - `data/raw/csv/data.csv` (create the folder `csv`)
   - `data/raw/xml.zip`

5. Unzip the XML files into `data/raw/xml`:

   ```
   Expand-Archive data/raw/xml.zip -DestinationPath data/raw/xml
   ```

   The folder must then contain 5,856 XML files.
6. Start Jupyter with `jupyter lab`.
7. Run the notebooks in order, 01a to 06. Do not run 06 before 8 January 2027.

## Data

Source: flight files supplied by the teacher. **The data is not public: never commit it or share it outside the team.**
Team members get it from our shared drive. Without it, the notebooks cannot be run.

`data/raw` is read-only and must contain:

| Path | Content | In git |
|---|---|---|
| `data/raw/csv/data.csv` | Main file: 157,718 rows, 9 columns | No, shared drive |
| `data/raw/xml.zip` | The 5,856 XML files, zipped | No, shared drive |
| `data/raw/xml/` | The same files, unzipped | No, unzip `xml.zip` |
| `data/raw/DataReadme.md` | Description of the fields | Yes |
| `data/raw/CodeContextDescription.md` | Description of the status codes | Yes |

They come from `dataset/`, the original delivery, which is not in git.
`data/processed` and `outputs/models` are not in git either: run the notebooks to rebuild them.
The same goes for `outputs/tables/suspicious_rows.csv`, which contains full rows of the data.
The teacher's `train.csv` and `test.csv` are not used.

## Folders

| Folder | Content |
|---|---|
| `data/raw` | Original data, never changed |
| `data/external` | Holidays and weather |
| `data/processed` | Cleaned data and features |
| `docs` | Decisions and data dictionary (the project plan is not public: ask Alaa) |
| `notebooks` | The nine notebooks |
| `src` | Shared functions |
| `outputs` | `figures`, `tables`, `models` |
| `report` | Final report |

## Notebooks

| Notebook | Owner | Content |
|---|---|---|
| `01a_data_quality` | Alaa | Load and describe data.csv, quality checks, missing values |
| `01b_xml_exploration` | Lydia | XML files, exploration of the traffic |
| `02a_cleaning` | Alaa | Data selection, cleaning, cleaning log |
| `02b_labels_and_features` | Lydia | Outcome, late label, features |
| `02c_split_and_pipeline` | Amanda | Split by date, preprocessing pipeline, leakage checks |
| `03_rules_and_day_types` | Alaa, Lydia | Association rules (Alaa) and types of days (Lydia) |
| `04_cancellation_model` | Amanda | Baselines, models, tuning, explanation |
| `05_late_arrival_model` | Lydia | Baselines, models, tuning, errors |
| `06_final_evaluation` | Amanda | Single test run, results by month |

## Branches

One branch per task, not per person. `main` holds finished work only: never commit to it directly.

Name the branch `type/short-description`:

| Type | Use it for | Example |
|---|---|---|
| `data` | Quality checks, cleaning, features, split | `data/cleaning` |
| `analysis` | Exploration, rules, types of days | `analysis/day-types` |
| `model` | Models and evaluation | `model/late-arrivals` |
| `docs` | Documents and report | `docs/branch-rules` |
| `fix` | Corrections | `fix/late-label` |

1. Start from an updated `main`:

   ```
   git switch main
   git pull
   git switch -c type/short-description
   ```

2. Commit your work, then push the branch:

   ```
   git push -u origin type/short-description
   ```

3. Open a pull request to `main` on GitHub.
4. After the merge, delete the branch on GitHub and on your computer:

   ```
   git switch main
   git pull
   git branch -d type/short-description
   git push origin --delete type/short-description
   ```

   Skip the last command if the branch was already deleted on GitHub.

Edit only the notebooks you own: owners are listed in [Notebooks](#notebooks).
`03_rules_and_day_types` has two owners: agree on who edits it before you open it.

Run `02a`, `02b` and `02c` in this order: each one reads the file that the previous one saved in `data/processed`.

## Reproducibility

- Python 3.15; package versions are in [requirements.txt](requirements.txt).
- Random seed: 42 everywhere.
- Row counts to reach: 157,718 loaded, 157,329 after cleaning, 129,994 for cancellations (3,482 cancelled),
  58,857 for late arrivals (11,339 late).
