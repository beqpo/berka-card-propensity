# Databricks notebook source
import pandas as pd

df = spark.table("learn_get_started_de_beqpobiz.berka.gold_card_features").toPandas()
print(df.shape)
df.head()

# COMMAND ----------

print(df.isnull().sum())
print()
print("card rate:", round(df.target.mean(), 3))
df.describe()

# COMMAND ----------

y = df["target"]

X = df.drop(columns=["target", "account_id", "district_id"])   # убираем target и ID

X = pd.get_dummies(X, columns=["statement_freq"], drop_first=True, dtype=int)   # текст → 0/1

X = X.fillna(X.median())   # пропуски → медиана

X.head()

# COMMAND ----------

from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.tools.tools import add_constant

Xc = add_constant(X)
vif = pd.DataFrame({
    "feature": X.columns,
    "VIF": [variance_inflation_factor(Xc.values, i + 1) for i in range(X.shape[1])]
}).sort_values("VIF", ascending=False)
vif

# COMMAND ----------

def vif_table(X):
    Xc = add_constant(X)
    return pd.DataFrame({
        "feature": X.columns,
        "VIF": [variance_inflation_factor(Xc.values, i + 1) for i in range(X.shape[1])]
    }).sort_values("VIF", ascending=False)

X_sel = X.copy()
while True:
    v = vif_table(X_sel)
    top = v.iloc[0]
    if top.VIF <= 10:
        break
    print("убираю:", top.feature, "VIF =", round(top.VIF, 1))
    X_sel = X_sel.drop(columns=top.feature)

vif_table(X_sel)

# COMMAND ----------

from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X_sel, y, test_size=0.25, random_state=1, stratify=y
)
print(y_train.mean().round(3), y_test.mean().round(3))

# COMMAND ----------

from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)

model = LogisticRegression(max_iter=1000)
model.fit(X_train_s, y_train)

# COMMAND ----------

from sklearn.metrics import roc_auc_score

p_test = model.predict_proba(X_test_s)[:, 1]
auc = roc_auc_score(y_test, p_test)
print("AUC: ", round(auc, 3))
print("Gini:", round(2 * auc - 1, 3))

# COMMAND ----------

import numpy as np

coef = pd.DataFrame({
    "feature": X_sel.columns,
    "coef": model.coef_[0],
    "odds_ratio": np.exp(model.coef_[0])
}).sort_values("coef", ascending=False)
coef

# COMMAND ----------

import statsmodels.api as sm

X_train_sm = sm.add_constant(
    pd.DataFrame(X_train_s, columns=X_sel.columns, index=X_train.index)
)
logit = sm.Logit(y_train, X_train_sm).fit()
print(logit.summary())

# COMMAND ----------

p_train = model.predict_proba(X_train_s)[:, 1]
print("AUC train:", round(roc_auc_score(y_train, p_train), 3))
print("AUC test: ", round(auc, 3))

# COMMAND ----------

from sklearn.metrics import precision_score, recall_score

print("— Порог —")
for t in [0.5, 0.3, 0.2]:
    pred = (p_test >= t).astype(int)
    print(f"порог {t}: precision = {precision_score(y_test, pred, zero_division=0):.2f}, "
          f"recall = {recall_score(y_test, pred):.2f}")

print("\n— Топ клиентов —")
res = pd.DataFrame({"y": y_test.values, "p": p_test}).sort_values("p", ascending=False)
n = len(res)
for share in [0.1, 0.2, 0.3]:
    top = res.head(int(n * share))
    print(f"топ {int(share*100)}%: precision = {top.y.mean():.2f}, "
          f"recall = {top.y.sum() / res.y.sum():.2f}, "
          f"lift = {top.y.mean() / res.y.mean():.1f}x")

# COMMAND ----------

pvals = logit.pvalues.drop("const").sort_values(ascending=False)
print(pvals.round(3))

keep = pvals[pvals < 0.05].index.tolist()
drop = pvals[pvals >= 0.05].index.tolist()
print("\nоставляю:", keep)
print("убираю:  ", drop)

# COMMAND ----------

X_train2, X_test2 = X_train[keep], X_test[keep]

scaler2 = StandardScaler()
X_train2_s = scaler2.fit_transform(X_train2)
X_test2_s  = scaler2.transform(X_test2)

model2 = LogisticRegression(max_iter=1000).fit(X_train2_s, y_train)

auc2_train = roc_auc_score(y_train, model2.predict_proba(X_train2_s)[:, 1])
auc2_test  = roc_auc_score(y_test,  model2.predict_proba(X_test2_s)[:, 1])

print(f"Модель 1: {X_train.shape[1]} признаков | AUC train {roc_auc_score(y_train, p_train):.3f} | test {auc:.3f}")
print(f"Модель 2: {len(keep)} признаков | AUC train {auc2_train:.3f} | test {auc2_test:.3f}")