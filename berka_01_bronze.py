# Databricks notebook source
cat, sch = "learn_get_started_de_beqpobiz", "berka"
tables = ["account", "card", "client", "disp", "district", "loan", "order", "trans"]
sep = ";"   # ← поменяй на "," если в файле запятые

for t in tables:
    spark.sql(f"CREATE TABLE IF NOT EXISTS {cat}.{sch}.bronze_{t}")
    spark.sql(f"""
        COPY INTO {cat}.{sch}.bronze_{t}
        FROM '/Volumes/{cat}/{sch}/raw/'
        FILEFORMAT = CSV
        FILES = ('{t}.csv')
        FORMAT_OPTIONS ('header' = 'true', 'sep' = '{sep}', 'inferSchema' = 'true')
        COPY_OPTIONS ('mergeSchema' = 'true')
    """)
    print(t, "✅")

# COMMAND ----------

# MAGIC %sql
# MAGIC USE CATALOG learn_get_started_de_beqpobiz;
# MAGIC USE SCHEMA berka;
# MAGIC
# MAGIC SELECT 'account' AS t, COUNT(*) AS n FROM bronze_account
# MAGIC UNION ALL SELECT 'card',     COUNT(*) FROM bronze_card
# MAGIC UNION ALL SELECT 'client',   COUNT(*) FROM bronze_client
# MAGIC UNION ALL SELECT 'disp',     COUNT(*) FROM bronze_disp
# MAGIC UNION ALL SELECT 'district', COUNT(*) FROM bronze_district
# MAGIC UNION ALL SELECT 'loan',     COUNT(*) FROM bronze_loan
# MAGIC UNION ALL SELECT 'order',    COUNT(*) FROM bronze_order
# MAGIC UNION ALL SELECT 'trans',    COUNT(*) FROM bronze_trans;