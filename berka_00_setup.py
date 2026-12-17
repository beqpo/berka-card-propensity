# Databricks notebook source
# MAGIC %sql
# MAGIC CREATE SCHEMA IF NOT EXISTS learn_get_started_de_beqpobiz.berka;
# MAGIC CREATE VOLUME IF NOT EXISTS learn_get_started_de_beqpobiz.berka.raw;

# COMMAND ----------

display(dbutils.fs.ls("/Volumes/learn_get_started_de_beqpobiz/berka/raw/"))

for row in spark.read.text("/Volumes/learn_get_started_de_beqpobiz/berka/raw/account.csv").limit(3).collect():
    print(row.value)