# Databricks notebook source
# MAGIC %sql
# MAGIC USE CATALOG learn_get_started_de_beqpobiz;
# MAGIC USE SCHEMA berka;
# MAGIC SELECT * FROM bronze_trans LIMIT 5;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE silver_account AS
# MAGIC SELECT
# MAGIC   account_id,
# MAGIC   district_id,
# MAGIC   CASE frequency
# MAGIC     WHEN 'POPLATEK MESICNE'   THEN 'monthly'
# MAGIC     WHEN 'POPLATEK TYDNE'     THEN 'weekly'
# MAGIC     WHEN 'POPLATEK PO OBRATU' THEN 'after_transaction'
# MAGIC   END AS statement_freq,
# MAGIC   to_date(concat('19', CAST(date AS STRING)), 'yyyyMMdd') AS opened_date
# MAGIC FROM bronze_account;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE silver_client AS
# MAGIC SELECT
# MAGIC   client_id,
# MAGIC   district_id,
# MAGIC   make_date(1900 + (birth_number DIV 10000),
# MAGIC             (birth_number DIV 100) % 100 % 50,
# MAGIC             birth_number % 100) AS birth_date
# MAGIC FROM bronze_client;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE silver_disp AS
# MAGIC SELECT disp_id, client_id, account_id, lower(type) AS role
# MAGIC FROM bronze_disp;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE silver_card AS
# MAGIC SELECT
# MAGIC   card_id,
# MAGIC   disp_id,
# MAGIC   type AS card_type,
# MAGIC   to_date(concat('19', substr(issued, 1, 6)), 'yyyyMMdd') AS issued_date
# MAGIC FROM bronze_card;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE silver_loan AS
# MAGIC SELECT
# MAGIC   loan_id, account_id,
# MAGIC   to_date(concat('19', CAST(date AS STRING)), 'yyyyMMdd') AS loan_date,
# MAGIC   CAST(amount AS DOUBLE) AS amount,
# MAGIC   duration, payments, status
# MAGIC FROM bronze_loan;

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE silver_trans AS
# MAGIC SELECT
# MAGIC   trans_id,
# MAGIC   account_id,
# MAGIC   to_date(concat('19', CAST(date AS STRING)), 'yyyyMMdd') AS trans_date,
# MAGIC   CASE type
# MAGIC     WHEN 'PRIJEM' THEN 'credit'
# MAGIC     ELSE 'debit'
# MAGIC   END AS direction,
# MAGIC   CASE operation
# MAGIC     WHEN 'VYBER KARTOU'   THEN 'card_withdrawal'
# MAGIC     WHEN 'VKLAD'          THEN 'cash_deposit'
# MAGIC     WHEN 'PREVOD Z UCTU'  THEN 'transfer_in'
# MAGIC     WHEN 'VYBER'          THEN 'cash_withdrawal'
# MAGIC     WHEN 'PREVOD NA UCET' THEN 'transfer_out'
# MAGIC     ELSE 'other'
# MAGIC   END AS operation,
# MAGIC   CAST(amount AS DOUBLE)  AS amount,
# MAGIC   CAST(balance AS DOUBLE) AS balance
# MAGIC FROM bronze_trans
# MAGIC WHERE trans_id IS NOT NULL;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC   MIN(trans_date) AS first_date,
# MAGIC   MAX(trans_date) AS last_date,
# MAGIC   COUNT(*)        AS rows,
# MAGIC   COUNT_IF(trans_date IS NULL) AS bad_dates
# MAGIC FROM silver_trans;