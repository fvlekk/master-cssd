# TP Data Scientist: severity of French road accidents in 2024

M1 CSSD, Conférence industrielle (Ilyes Zeroual), 2026/2027.

Predict, when the emergency call comes in, whether a road accident will cause at least one death or hospitalisation.
Open data: BAAC 2024 (ONISR, data.gouv.fr), 54,402 accidents, 36.1% of them severe.

**The deliverable is [`TP_Data_Scientist_SEHILI_Falek.ipynb`](TP_Data_Scientist_SEHILI_Falek.ipynb)**: executed from top to
bottom, with the answers to the 16 questions (in French) and the model card.

## Results

| | Average precision | Recall | Precision |
|---|---|---|---|
| Baseline (majority class) | 0.361 | 0% | 0% |
| HistGradientBoosting, cross-validation | 0.707 | 80.0% | 59.4% |
| **HistGradientBoosting, test set (used once)** | **0.723** | **82.0%** | **59.6%** |

Threshold 0.312, set on the training set for a recall of at least 80%. Main limit: recall drops to 2% in Paris and 40% in the
rest of Île-de-France, so the model must not be used as is to allocate rescue teams (question 14).

## Layout
- `TP_Data_Scientist_SEHILI_Falek.ipynb`: the whole lab.
- `bonus_pyspark.py`: optional, the same cross-validation folds with PySpark MLlib.
- `resultats/`: figures, tables and scores written by the real run.
- `data/` (not in git): the four CSV files, downloaded by the notebook when missing.

## Run
Needs [uv](https://docs.astral.sh/uv/). About 3 minutes, 4 processes at most.
```bash
uv sync
uv run jupyter nbconvert --to notebook --execute --inplace TP_Data_Scientist_SEHILI_Falek.ipynb
```
Without uv: `pip install pandas scikit-learn matplotlib jupyter`, then "Restart & Run All" (other library versions give very close, not identical, numbers).

PySpark bonus (Java 8, 11 or 17; run the notebook first, it exports the folds):
```bash
env -u SPARK_HOME -u HADOOP_CONF_DIR uv run --group spark python bonus_pyspark.py
```

## Choices
- `lieux` does not have one row per accident (70,248 rows for 54,402 accidents, one per road at a junction): it is aggregated
  before the join.
- Only variables known or guessable at the time of the call are used. The investigation ones (seat belt, manoeuvre, impact point)
  would add 0.005 of average precision.
- The statement has no question 3; part 4 refers to it as the baseline, so it is defined there.
