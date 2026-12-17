# Databricks notebook source
# MAGIC %sql
# MAGIC USE CATALOG learn_get_started_de_beqpobiz;
# MAGIC USE SCHEMA berka;
# MAGIC
# MAGIC SELECT
# MAGIC   assert_true(COUNT(*) > 1000000,              'silver_trans: мало строк!'),
# MAGIC   assert_true(COUNT_IF(trans_date IS NULL) = 0, 'silver_trans: есть пустые даты!'),
# MAGIC   assert_true(COUNT_IF(account_id IS NULL) = 0, 'silver_trans: есть пустые account_id!')
# MAGIC FROM silver_trans;