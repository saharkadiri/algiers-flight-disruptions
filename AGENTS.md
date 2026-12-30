# Rules for this project

These rules apply to everyone who works here, people and AI assistants.

1. **Raw data is read-only.** Never edit, move or delete anything in `data/raw`. Write results to `data/processed`.
2. **Read `data.csv` with every column as text:** `pd.read_csv("data/raw/csv/data.csv", dtype=str, keep_default_na=False)`.
   Convert types afterwards, in code.
3. **Follow [docs/decisions.md](docs/decisions.md).** Do not invent other definitions. If a decision changes, record it there first.
4. **Split by date, never shuffle.** Cross-validation folds are cut by whole days, in time order. The split dates are a setting.
   The split is made once, in `02c_split_and_pipeline`.
5. **Fit preprocessing on the training data only** (encoding, scaling, imputation, feature selection, resampling).
   Then apply it to validation and test. The pipeline is built in `02c_split_and_pipeline`.
6. **Never use the test set before 8 January 2027.** It is used once, in `06_final_evaluation`.
   - Quality checks and cleaning may use the whole file.
   - Until 8 January, the test period (1 July to 3 December 2024) must not be used to choose features, models, rules or
     thresholds, or to study outcomes.
7. **Use a fixed random seed:** `SEED = 42`, passed to every function that uses randomness.
8. **Use relative paths only.** Paths in these documents start at the project root; in a notebook, begin with `ROOT = Path("..")`.
   No path such as `C:\Users\...`.
9. **One branch per task**, created from an updated `main` and named `type/short-description`.
   Types: `data`, `analysis`, `model`, `docs`, `fix`. Delete it after the merge.
10. **Never commit directly to `main`.**
11. **Never edit a teammate's notebook.** Owners are listed in [README.md](README.md).
12. **Clear nothing in `data/raw`:** no deleting, emptying or overwriting, including `xml.zip` and the unzipped `xml` folder.

Column meanings are in [docs/data_dictionary.md](docs/data_dictionary.md).
