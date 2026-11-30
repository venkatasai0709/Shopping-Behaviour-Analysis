# Customer Shopping Behaviour Analysis

End-to-end data analytics project: cleaning 3,900 customer transactions in **Python (Pandas)**, answering business questions in **MySQL**, and presenting the results in an interactive **Power BI** dashboard.

![Python](https://img.shields.io/badge/Python-Pandas-blue) ![MySQL](https://img.shields.io/badge/MySQL-8.0-orange) ![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow)

## Business Problem

A retail company wants to understand how customers shop: which categories drive revenue, how loyal customers are, how much sales depend on discounts, and who converts to a subscription. The goal is to turn raw transaction data into insights that marketing and product teams can explore themselves.

## Dataset

3,900 rows × 18 columns: customer demographics (age, gender, location), purchase details (item, category, amount, size, colour, season), behaviour (previous purchases, purchase frequency, payment and shipping type) and engagement (review rating, subscription, discount, promo code).

The schema matches the public Kaggle *Customer Shopping Trends* dataset. `data/generate_dataset.py` builds a stand-in with the same columns so the project runs out of the box; to use the real data, download it from Kaggle and save it as `data/customer_shopping_behavior.csv`.

## Project Structure

```
customer-shopping-behaviour-analysis/
├── data/
│   ├── generate_dataset.py            # builds the raw dataset (same schema as Kaggle)
│   ├── customer_shopping_behavior.csv # raw data (3,900 rows)
│   └── customer_shopping_cleaned.csv  # output of the Python stage
├── python/
│   ├── customer_analysis.ipynb        # notebook version with outputs
│   └── customer_analysis.py           # same pipeline as a script
├── sql/
│   ├── 01_create_and_load.sql         # database, table and CSV import
│   └── 02_business_queries.sql        # 12 business questions
├── powerbi/
│   ├── POWER_BI_GUIDE.md              # step-by-step dashboard build + DAX
│   └── theme.json                     # report colour theme
├── images/                            # EDA charts (+ dashboard screenshot)
├── requirements.txt
└── README.md
```

## How to Run

```bash
pip install -r requirements.txt

# 1. (optional) regenerate the raw data
python data/generate_dataset.py

# 2. clean, engineer features, export, and load to MySQL
export MYSQL_URL="mysql+pymysql://root:<password>@localhost:3306/customer_behavior"   # Windows: set MYSQL_URL=...
python python/customer_analysis.py

# 3. run sql/02_business_queries.sql in MySQL Workbench
# 4. build the dashboard following powerbi/POWER_BI_GUIDE.md
```

Create the empty database first with `CREATE DATABASE customer_behavior;`. If you'd rather not use `MYSQL_URL`, run `sql/01_create_and_load.sql` to import the cleaned CSV.

## Workflow

### 1. Python – Cleaning & Feature Engineering

- Standardised all column names to snake_case for SQL compatibility.
- Filled 37 missing `review_rating` values with the **median rating of each product category** (`groupby().transform()`), which respects differences between categories better than a single global value.
- Dropped `promo_code_used` after confirming it was identical to `discount_applied`.
- Built four equal-sized **age cohorts with `pd.qcut`**: Young Adult, Adult, Middle-aged, Senior.
- Converted text purchase frequency (Weekly, Monthly, Annually…) into **numeric days** (`purchase_frequency_days`).
- Segmented customers into New / Returning / Loyal from `previous_purchases` using `pd.cut`.
- Exported the clean data and loaded it into MySQL with SQLAlchemy.

### 2. SQL – Business Questions

`sql/02_business_queries.sql` answers 12 questions using aggregations, `CASE`, **CTEs**, and window functions (`SUM() OVER ()`, **`ROW_NUMBER() OVER (PARTITION BY …)`**). Examples:

- Revenue share by category (CTE + windowed grand total)
- Top 3 items in each category (`ROW_NUMBER` partitioned by category)
- New vs Returning vs Loyal customer split
- Discount dependency rate by product
- Subscription conversion of repeat vs occasional buyers
- Best-selling category in each season

### 3. Power BI – Dashboard

KPI cards (revenue, customers, average purchase, rating, discount dependency rate, subscription conversion rate), slicers for gender, category, age group, season, subscription and shipping, and cross-filtering charts for revenue by category, age group, season and location.

![Dashboard](images/dashboard.png)

## Key Findings

| Metric | Value |
|---|---|
| Customers | 3,900 |
| Total revenue | $233,145 |
| Average purchase | $59.78 |
| Clothing share of revenue | 45.0% ($104,840) |
| Loyal customers (>10 previous purchases) | 79.7% |
| Discount usage rate | 35.1% |
| Subscription rate | 26.0% |

1. **Clothing dominates** with 45% of revenue, followed by Accessories (31%), Footwear (16%) and Outerwear (8%). Clothing is the top category in every season.
2. **The customer base is highly loyal**: about 80% of customers have more than 10 past purchases, while only 2% are first-time buyers.
3. **Discounts don't raise basket size**: 664 customers used a discount and still spent above average, and items like Shirts and Jewelry have the highest discount dependency (~39–40%).
4. **Subscriptions aren't converting loyalty**: only 26% subscribe, and subscribers spend about the same per order as non-subscribers.
5. **Young Adults generate the most revenue** of the four age cohorts, though the spread across cohorts is narrow.

![Revenue by category](images/revenue_by_category.png)

## Recommendations

- Use the large loyal base to grow subscriptions: target customers with 10+ purchases with a subscription offer tied to exclusive perks rather than flat discounts.
- Review discounting on high-dependency items (Shirts, Jewelry, Pants) to protect margin.
- Keep Clothing stocked and promoted year-round; test bundles that pair Clothing with Accessories to lift order value.
- Build first-purchase journeys for the small New segment to keep the acquisition pipeline healthy.

## Tools

Python (Pandas, NumPy, Matplotlib, SQLAlchemy) · MySQL 8 · Power BI Desktop (DAX, Power Query)
