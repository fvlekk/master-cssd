"""Bonus : reproduit la validation croisée du notebook avec PySpark MLlib, sur les mêmes plis.

À lancer après le notebook, qui écrit data/entrainement_plis.csv. Voir README.md pour la commande.
"""
import csv
import statistics
import time
from pathlib import Path

from pyspark.ml import Pipeline
from pyspark.ml.classification import GBTClassifier, LogisticRegression
from pyspark.ml.feature import Imputer, OneHotEncoder, StandardScaler, StringIndexer, VectorAssembler
from pyspark.ml.functions import vector_to_array
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from sklearn.metrics import average_precision_score, f1_score, recall_score

ICI = Path(__file__).resolve().parent
CATEGORIES = ["lum", "agg", "int", "atm", "col", "mois", "heure", "dep",
              "catr", "circ", "vosp", "prof", "plan", "surf", "infra", "situ"]

spark = (SparkSession.builder.appName("bonus-baac").master("local[4]")
         .config("spark.driver.memory", "2g")
         .config("spark.sql.shuffle.partitions", "8")
         .config("spark.hadoop.fs.defaultFS", "file:///")
         .getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

table = spark.read.csv(f"file://{ICI}/data/entrainement_plis.csv", header=True)
NUMERIQUES = [c for c in table.columns if c not in CATEGORIES + ["grave", "pli"]]
table = table.select(*CATEGORIES, *[F.col(c).cast("double") for c in NUMERIQUES],
                     F.col("grave").cast("double"), F.col("pli").cast("int")).cache()

# Imputation, one-hot et normalisation, comme dans le notebook. Une catégorie manquante ou inconnue a son propre indice.
pretraitement = [
    StringIndexer(inputCols=CATEGORIES, outputCols=[f"{c}_i" for c in CATEGORIES], handleInvalid="keep"),
    OneHotEncoder(inputCols=[f"{c}_i" for c in CATEGORIES], outputCols=[f"{c}_v" for c in CATEGORIES]),
    Imputer(strategy="median", inputCols=NUMERIQUES, outputCols=[f"{c}_m" for c in NUMERIQUES]),
    VectorAssembler(inputCols=[f"{c}_m" for c in NUMERIQUES], outputCol="numeriques"),
    StandardScaler(inputCol="numeriques", outputCol="numeriques_n", withMean=True),
    VectorAssembler(inputCols=["numeriques_n"] + [f"{c}_v" for c in CATEGORIES], outputCol="features")]
MODELES = {
    "Régression logistique (MLlib, équilibrée)": LogisticRegression(labelCol="grave", weightCol="poids", maxIter=100),
    "Gradient boosting (MLlib, 60 arbres)": GBTClassifier(labelCol="grave", maxIter=60, maxDepth=5, seed=42)}

lignes = []
for nom, modele in MODELES.items():
    debut, plis = time.time(), []
    for k in range(3):
        train, val = table.filter(F.col("pli") != k), table.filter(F.col("pli") == k)
        n, n_graves = train.agg(F.count("*"), F.sum("grave")).first()
        poids = F.when(F.col("grave") == 1, n / (2 * n_graves)).otherwise(n / (2 * (n - n_graves)))
        predictions = Pipeline(stages=[*pretraitement, modele]).fit(train.withColumn("poids", poids)).transform(val)
        vrai, proba = zip(*predictions.select("grave", vector_to_array("probability")[1]).collect())
        predit = [int(p >= 0.5) for p in proba]
        plis.append((average_precision_score(vrai, proba), recall_score(vrai, predit), f1_score(vrai, predit)))
    ap, rappel, f1 = (list(m) for m in zip(*plis))
    lignes.append([nom, *(round(statistics.mean(m), 4) for m in (ap, rappel, f1)),
                   round(statistics.pstdev(ap), 4), round(time.time() - debut)])
    print(lignes[-1], flush=True)

with (ICI / "resultats" / "scores_pyspark.csv").open("w", newline="", encoding="utf-8") as f:
    ecriture = csv.writer(f)
    ecriture.writerow(["modele", "average_precision", "recall", "f1", "écart-type AP", "durée (s)"])
    ecriture.writerows(lignes)
spark.stop()
