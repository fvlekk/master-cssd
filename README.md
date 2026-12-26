# Master CSSD (Université Paris 8)

Labs and projects of my Master in Cybersecurity and Data Science, grouped by subject. Each lab keeps the output of its real run.

## Start here: how severe will this road accident be?

[`data-science/tp-accidents`](data-science/tp-accidents) predicts, from what is known when the emergency call comes in, whether an accident will cause a death or a hospitalisation. Open data, 54,402 French accidents in 2024.

![Precision-recall curve, cross-validation and test set](data-science/tp-accidents/resultats/03_precision_rappel.png)

| Test set, used once | Average precision | Recall | Precision |
|---|---|---|---|
| Baseline | 0.361 | 0% | 0% |
| HistGradientBoosting | **0.723** | **82.0%** | **59.6%** |

The error analysis matters more than the score: recall falls to 2% in Paris, so the model must not be used as is to allocate rescue teams. The [notebook](data-science/tp-accidents/TP_Data_Scientist_SEHILI_Falek.ipynb) explains why and ends with a model card.

## All labs

| Folder | Content |
|---|---|
| [`bases-de-donnees/`](bases-de-donnees) | [`tp-jdbc`](bases-de-donnees/tp-jdbc): Java/JDBC on Oracle (queries, metadata, DML/DDL, transactions). [`tp-bd-distribuees`](bases-de-donnees/tp-bd-distribuees): data split across two Oracle schemas, cross-schema foreign key, synonyms. |
| [`data/`](data) | [`tp-hadoop-spark`](data/tp-hadoop-spark): French road accidents 2024 on HDFS, Hive and Spark (RDD and DataFrame), with a report. |
| [`machine-learning/`](machine-learning) | `projet-fraude-faux-conseiller`: fake bank advisor fraud detection (team project, private repository linked as a submodule). |
| [`python/`](python) | Optimisation course: simplex method in Python, C++ and a web version. |
| [`data-science/`](data-science) | [`tp-accidents`](data-science/tp-accidents): severity of French road accidents 2024 predicted with scikit-learn (executed notebook: preparation without leakage, cross-validation, threshold choice, error and fairness analysis, model card). |

The database labs run on Oracle Free in Docker: each folder has a `run.sh` that starts its container and replays the lab.
Statements and course slides belong to the teachers and are not published here.
