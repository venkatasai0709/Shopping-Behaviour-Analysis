"""
Customer Shopping Behaviour Analysis - Python (Pandas) stage
=============================================================
1. Load & inspect the raw data
2. Clean it (column names, null imputation, redundant column)
3. Engineer features (age cohorts with pd.qcut, purchase frequency in days,
   customer segment)
4. Quick EDA charts
5. Export the clean file for Power BI and load it into MySQL

Run from the project root:   python python/customer_analysis.py
MySQL load is optional: set MYSQL_URL to enable it, e.g.
    export MYSQL_URL="mysql+pymysql://root:password@localhost:3306/customer_behavior"
"""
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "customer_shopping_behavior.csv"
CLEAN = ROOT / "data" / "customer_shopping_cleaned.csv"
IMG = ROOT / "images"
IMG.mkdir(exist_ok=True)

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 30)


def banner(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


# ---------------------------------------------------------------------------
# 1. LOAD & INSPECT
# ---------------------------------------------------------------------------
df = pd.read_csv(RAW)

banner("1. RAW DATA OVERVIEW")
print(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
print(df.head())
df.info()
print("\nSummary statistics:\n", df.describe(include="all").T)
print("\nMissing values per column:\n", df.isnull().sum()[df.isnull().sum() > 0])
print("\nDuplicate rows:", df.duplicated().sum())

# ---------------------------------------------------------------------------
# 2. CLEANING
# ---------------------------------------------------------------------------
banner("2. CLEANING")

# 2a. snake_case column names so they are SQL-friendly
df.columns = (df.columns.str.strip()
                         .str.lower()
                         .str.replace(" ", "_"))
df = df.rename(columns={"purchase_amount_(usd)": "purchase_amount"})
print("Columns:", list(df.columns))

# 2b. Category-median imputation for review_rating
#     (ratings differ by product category, so a category median is fairer
#      than one global value)
nulls_before = df["review_rating"].isnull().sum()
category_medians = df.groupby("category")["review_rating"].median()
print("\nMedian rating per category:\n", category_medians)

df["review_rating"] = df.groupby("category")["review_rating"].transform(
    lambda s: s.fillna(s.median())
)
print(f"\nreview_rating nulls: {nulls_before} -> {df['review_rating'].isnull().sum()}")

# 2c. Drop redundant column: promo_code_used is identical to discount_applied
identical = (df["discount_applied"] == df["promo_code_used"]).all()
print(f"promo_code_used identical to discount_applied? {identical}")
if identical:
    df = df.drop(columns="promo_code_used")
    print("Dropped promo_code_used")

# ---------------------------------------------------------------------------
# 3. FEATURE ENGINEERING
# ---------------------------------------------------------------------------
banner("3. FEATURE ENGINEERING")

# 3a. Age cohorts with quantile binning (equal-sized groups)
age_labels = ["Young Adult", "Adult", "Middle-aged", "Senior"]
df["age_group"] = pd.qcut(df["age"], q=4, labels=age_labels)
age_edges = pd.qcut(df["age"], q=4).cat.categories
for label, edge in zip(age_labels, age_edges):
    print(f"{label:<12} {edge}")
print(df["age_group"].value_counts().sort_index())

# 3b. Purchase frequency text -> numeric days between purchases
frequency_map = {
    "Weekly": 7,
    "Fortnightly": 14,
    "Bi-Weekly": 14,
    "Monthly": 30,
    "Quarterly": 90,
    "Every 3 Months": 90,
    "Annually": 365,
}
df["purchase_frequency_days"] = df["frequency_of_purchases"].map(frequency_map)
unmapped = df["purchase_frequency_days"].isnull().sum()
assert unmapped == 0, f"{unmapped} frequency values not mapped"
print("\nPurchase frequency (days):\n",
      df[["frequency_of_purchases", "purchase_frequency_days"]]
      .drop_duplicates().sort_values("purchase_frequency_days").to_string(index=False))

# 3c. Customer segment from purchase history
df["customer_segment"] = pd.cut(
    df["previous_purchases"],
    bins=[0, 1, 10, float("inf")],
    labels=["New", "Returning", "Loyal"],
)
print("\nCustomer segments:\n", df["customer_segment"].value_counts())

# ---------------------------------------------------------------------------
# 4. KEY METRICS + EDA CHARTS
# ---------------------------------------------------------------------------
banner("4. KEY METRICS")
total_revenue = df["purchase_amount"].sum()
cat_rev = df.groupby("category")["purchase_amount"].sum().sort_values(ascending=False)
loyal_share = (df["customer_segment"] == "Loyal").mean()
discount_rate = (df["discount_applied"] == "Yes").mean()
sub_rate = (df["subscription_status"] == "Yes").mean()

print(f"Customers            : {df['customer_id'].nunique():,}")
print(f"Total revenue        : ${total_revenue:,.0f}")
print(f"Average order value  : ${df['purchase_amount'].mean():.2f}")
print(f"Average rating       : {df['review_rating'].mean():.2f}")
print(f"Loyal customers (>10 previous purchases): {loyal_share:.1%}")
print(f"Discount usage rate  : {discount_rate:.1%}")
print(f"Subscription rate    : {sub_rate:.1%}")
print("\nRevenue by category:")
for cat, rev in cat_rev.items():
    print(f"  {cat:<12} ${rev:>9,.0f}  ({rev / total_revenue:.1%})")

plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False,
                     "axes.spines.right": False})

# Chart 1: revenue by category
fig, ax = plt.subplots(figsize=(7, 4))
cat_rev.plot.bar(ax=ax, color="#2E86AB")
ax.set_title("Revenue by Category")
ax.set_ylabel("Revenue (USD)")
ax.set_xlabel("")
ax.tick_params(axis="x", rotation=0)
for i, v in enumerate(cat_rev.values):
    ax.text(i, v, f"${v / 1000:.0f}K", ha="center", va="bottom")
fig.tight_layout()
fig.savefig(IMG / "revenue_by_category.png")

# Chart 2: revenue by age group
fig, ax = plt.subplots(figsize=(7, 4))
df.groupby("age_group", observed=True)["purchase_amount"].sum().plot.bar(
    ax=ax, color="#F18F01")
ax.set_title("Revenue by Age Group")
ax.set_ylabel("Revenue (USD)")
ax.set_xlabel("")
ax.tick_params(axis="x", rotation=0)
fig.tight_layout()
fig.savefig(IMG / "revenue_by_age_group.png")

# Chart 3: customer segments
fig, ax = plt.subplots(figsize=(5, 5))
df["customer_segment"].value_counts().plot.pie(
    ax=ax, autopct="%1.1f%%", colors=["#2E86AB", "#A23B72", "#F18F01"])
ax.set_ylabel("")
ax.set_title("Customer Segments")
fig.tight_layout()
fig.savefig(IMG / "customer_segments.png")

# Chart 4: subscription vs average spend
fig, ax = plt.subplots(figsize=(5, 4))
df.groupby("subscription_status")["purchase_amount"].mean().plot.bar(
    ax=ax, color=["#A23B72", "#2E86AB"])
ax.set_title("Average Spend: Subscribers vs Non-subscribers")
ax.set_ylabel("Avg purchase (USD)")
ax.set_xlabel("")
ax.tick_params(axis="x", rotation=0)
fig.tight_layout()
fig.savefig(IMG / "subscription_avg_spend.png")
plt.close("all")
print(f"\nCharts saved to {IMG}")

# ---------------------------------------------------------------------------
# 5. EXPORT + LOAD TO MYSQL
# ---------------------------------------------------------------------------
banner("5. EXPORT")
df.to_csv(CLEAN, index=False, lineterminator="\n")  # same line endings on every OS
print(f"Clean file for Power BI: {CLEAN}  ({df.shape[0]:,} rows x {df.shape[1]} cols)")

mysql_url = os.getenv("MYSQL_URL")
if mysql_url:
    from sqlalchemy import create_engine

    engine = create_engine(mysql_url)
    # Save categoricals as plain text so MySQL gets VARCHAR columns
    out = df.astype({"age_group": "string", "customer_segment": "string"})
    out.to_sql("customer", engine, if_exists="replace", index=False)
    print("Loaded table `customer` into MySQL")
else:
    print("MYSQL_URL not set - skipped MySQL load "
          "(or import the clean CSV with sql/01_create_and_load.sql)")
