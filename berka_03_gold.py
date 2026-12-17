# Databricks notebook source
# MAGIC %sql
# MAGIC USE CATALOG learn_get_started_de_beqpobiz;
# MAGIC USE SCHEMA berka;
# MAGIC
# MAGIC CREATE OR REPLACE TABLE gold_card_features AS
# MAGIC WITH owners AS (           -- владельцы счетов + их данные
# MAGIC   SELECT d.account_id, c.birth_date, a.opened_date, a.statement_freq, a.district_id
# MAGIC   FROM silver_disp d
# MAGIC   JOIN silver_client  c ON d.client_id  = c.client_id
# MAGIC   JOIN silver_account a ON d.account_id = a.account_id
# MAGIC   WHERE d.role = 'owner'
# MAGIC ),
# MAGIC cards AS (                 -- когда на счёт выдали первую карту
# MAGIC   SELECT d.account_id, MIN(cd.issued_date) AS first_card_date
# MAGIC   FROM silver_card cd
# MAGIC   JOIN silver_disp d ON cd.disp_id = d.disp_id
# MAGIC   GROUP BY d.account_id
# MAGIC ),
# MAGIC trans_6m AS (              -- поведение за 6 месяцев ДО отсечки
# MAGIC   SELECT
# MAGIC     account_id,
# MAGIC     COUNT(*)                                                 AS trans_cnt_6m,
# MAGIC     SUM(CASE WHEN direction = 'credit' THEN amount ELSE 0 END) AS credit_sum_6m,
# MAGIC     SUM(CASE WHEN direction = 'debit'  THEN amount ELSE 0 END) AS debit_sum_6m,
# MAGIC     AVG(balance)                                             AS avg_balance_6m,
# MAGIC     MIN(balance)                                             AS min_balance_6m,
# MAGIC     COUNT_IF(operation = 'cash_withdrawal')                  AS cash_withdrawals_6m
# MAGIC   FROM silver_trans
# MAGIC   WHERE trans_date >= '1996-07-01' AND trans_date < '1997-01-01'
# MAGIC   GROUP BY account_id
# MAGIC ),
# MAGIC loans AS (                 -- был ли кредит до отсечки
# MAGIC   SELECT DISTINCT account_id, 1 AS has_loan
# MAGIC   FROM silver_loan
# MAGIC   WHERE loan_date < '1997-01-01'
# MAGIC )
# MAGIC SELECT
# MAGIC   o.account_id,
# MAGIC   FLOOR(datediff('1997-01-01', o.birth_date) / 365.25)      AS age,
# MAGIC   FLOOR(months_between('1997-01-01', o.opened_date))       AS tenure_months,
# MAGIC   o.statement_freq,
# MAGIC   o.district_id,
# MAGIC   COALESCE(t.trans_cnt_6m, 0)        AS trans_cnt_6m,
# MAGIC   COALESCE(t.credit_sum_6m, 0)       AS credit_sum_6m,
# MAGIC   COALESCE(t.debit_sum_6m, 0)        AS debit_sum_6m,
# MAGIC   t.avg_balance_6m,
# MAGIC   t.min_balance_6m,
# MAGIC   COALESCE(t.cash_withdrawals_6m, 0) AS cash_withdrawals_6m,
# MAGIC   COALESCE(l.has_loan, 0)            AS has_loan,
# MAGIC   CASE WHEN c.first_card_date >= '1997-01-01' THEN 1 ELSE 0 END AS target
# MAGIC FROM owners o
# MAGIC LEFT JOIN trans_6m t ON o.account_id = t.account_id
# MAGIC LEFT JOIN loans    l ON o.account_id = l.account_id
# MAGIC LEFT JOIN cards    c ON o.account_id = c.account_id
# MAGIC WHERE o.opened_date < '1996-07-01'                                    -- есть 6 мес. истории
# MAGIC   AND (c.first_card_date IS NULL OR c.first_card_date >= '1997-01-01'); -- карты ещё не было

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT
# MAGIC   COUNT(*)              AS clients,
# MAGIC   SUM(target)           AS took_card,
# MAGIC   ROUND(AVG(target), 3) AS card_rate
# MAGIC FROM gold_card_features;