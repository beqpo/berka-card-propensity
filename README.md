# Credit Card Propensity Model on Real Bank Data (Berka)

End-to-end project in **Databricks**: from raw bank files to a model that predicts
**which clients will take a credit card**.

- **Data engineering:** Medallion pipeline (Bronze → Silver → Gold) with quality checks, run as a Lakeflow Job
- **Data science:** logistic regression with feature selection (VIF + p-values), evaluated with AUC / Gini, precision / recall and lift

---

## Data

**Berka dataset** (PKDD'99 Financial Dataset): real, anonymized data from a Czech bank, 1993–1998.

| Table | Rows | What it is |
|---|---|---|
| trans | 1,056,320 | transactions |
| account | 4,500 | bank accounts |
| client | 5,369 | clients |
| disp | 5,369 | link client ↔ account (owner / disponent) |
| card | ~890 | issued cards |
| loan | 682 | loans |
| order | 6,471 | payment orders |
| district | 77 | district demographics |

Source: https://www.kaggle.com/datasets/marceloventura/the-berka-dataset

---

## Pipeline (Databricks, Medallion architecture)

```
CSV files (Unity Catalog volume)
   ↓  COPY INTO (idempotent: re-runs add 0 rows)
🥉 Bronze   8 raw tables, loaded as is
   ↓
🥈 Silver   clean tables
   ↓  quality check (assert_true: row count, no NULL dates / ids)
🥇 Gold     gold_card_features: 1 row = 1 client + target
```

**Lakeflow Job:** `bronze → silver → check → gold`. If the check fails, Gold is not rebuilt.

### Silver: what was cleaned
- Dates `930101` (YYMMDD) → `1993-01-01`
- Czech values translated: `PRIJEM` → `credit`, `VYDAJ` → `debit`, `POPLATEK MESICNE` → `monthly`, etc.
- Birth date taken from `birth_number` (for women, 50 is added to the month). **Gender is not kept and is not used in the model.**
- Types fixed (amounts → `DOUBLE`), empty ids removed

### Gold: how the target was built (no data leakage)

```
|--- features: 1996-07-01 … 1996-12-31 ---|--- target: 1997-01-01 … 1998-12-31 ---|
                                      cut-off date
```

- **Features** use only data **before** the cut-off date
- **Target = 1** if the account got its first card **after** the cut-off date
- Only clients **without a card** at the cut-off date and with **6 months of history**

Result: **2,677 clients**, **387 took a card** → card rate **14.5%** (imbalanced data).

---

## Model

**Features (before selection):** age, tenure, number of transactions, credit and debit sums,
average and minimum balance, cash withdrawals, has loan, statement frequency (one-hot).

**Steps**
1. Removed IDs (`account_id`, `district_id`)
2. **VIF:** removed features with VIF > 10, one by one → `credit_sum_6m` removed
3. Train / test split 75 / 25, `stratify=y`
4. `StandardScaler` (fit on train only) + `LogisticRegression`
5. **p-values** (Wald test, `statsmodels`) → removed 5 non-significant features (p > 0.05)

**Results**

| Model | Features | AUC train | AUC test | Gini test |
|---|---|---|---|---|
| Model 1 | 10 | 0.814 | 0.767 | 0.53 |
| **Model 2 (final)** | **5** | 0.812 | **0.767** | **0.53** |

Half the features, same test AUC → the simpler model is chosen.
McFadden pseudo R² = 0.19.

**Final features:** average balance, debit sum, tenure, minimum balance, age.

### What drives card take-up
- **Average balance** is the strongest driver (odds × ~5 per +1 standard deviation)
- **Longer-tenure clients** take the card **less** often
- At the same balance, clients who **spend more** take the card **less** often
- Loan, statement frequency and number of transactions were **not significant**

---

## Business use

A 0.5 threshold does not work here: with 14.5% positives, recall is only 0.14.
Better: rank clients by predicted probability and target the top group.

| Target group | Precision | Recall | Lift |
|---|---|---|---|
| Top 10% | 0.39 | 0.27 | 2.7× |
| **Top 20%** | **0.34** | **0.47** | **2.4×** |
| Top 30% | 0.28 | 0.59 | 2.0× |

**Offering the card to the top 20% of clients reaches 47% of future card holders,
and the campaign is 2.4× more efficient than offering it to random clients.**

---

## Next steps
- Validate with an **A/B test**: control group from the top 20% gets no offer, to measure the real uplift
- Try more features (district data, spending categories) and other models (Random Forest)
- Check stability over time (train on an earlier period, test on a later one)

---

## Tech
Databricks (Unity Catalog, Volumes, Delta tables, Lakeflow Jobs, serverless) ·
SQL · Python · pandas · scikit-learn · statsmodels
