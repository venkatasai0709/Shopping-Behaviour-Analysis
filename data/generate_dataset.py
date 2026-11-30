"""
generate_dataset.py
-------------------
Creates `customer_shopping_behavior.csv` (3,900 rows) with the same schema as the
public Kaggle "Customer Shopping Trends" dataset, including ~37 missing
Review Ratings so the cleaning step has something to fix.

If you have the real Kaggle CSV, skip this script and drop that file into
the data/ folder with the same name. Every other script works on either.

Run:  python data/generate_dataset.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 38
N = 3900
rng = np.random.default_rng(SEED)

CATALOG = {
    "Clothing": ["Blouse", "Sweater", "Jeans", "Shirt", "Shorts", "Dress",
                 "Pants", "Skirt", "Hoodie", "T-shirt", "Socks"],
    "Accessories": ["Jewelry", "Belt", "Sunglasses", "Handbag", "Scarf",
                    "Hat", "Gloves", "Backpack"],
    "Footwear": ["Sandals", "Shoes", "Sneakers", "Boots"],
    "Outerwear": ["Coat", "Jacket"],
}
CATEGORY_WEIGHTS = {"Clothing": 0.445, "Accessories": 0.318,
                    "Footwear": 0.154, "Outerwear": 0.083}

STATES = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
          "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii", "Idaho",
          "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana",
          "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota",
          "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
          "New Hampshire", "New Jersey", "New Mexico", "New York",
          "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon",
          "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota",
          "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
          "West Virginia", "Wisconsin", "Wyoming"]
COLORS = ["Gray", "Maroon", "Turquoise", "White", "Charcoal", "Silver", "Pink",
          "Purple", "Olive", "Gold", "Violet", "Teal", "Lavender", "Black",
          "Green", "Peach", "Red", "Cyan", "Brown", "Beige", "Orange", "Indigo",
          "Yellow", "Magenta", "Blue"]
SHIPPING = ["Free Shipping", "Standard", "Store Pickup", "Next Day Air",
            "Express", "2-Day Shipping"]
PAYMENT = ["PayPal", "Credit Card", "Cash", "Debit Card", "Venmo", "Bank Transfer"]
FREQUENCY = ["Every 3 Months", "Annually", "Quarterly", "Monthly",
             "Bi-Weekly", "Fortnightly", "Weekly"]


def build() -> pd.DataFrame:
    categories = rng.choice(list(CATEGORY_WEIGHTS),
                            size=N, p=list(CATEGORY_WEIGHTS.values()))
    items = [rng.choice(CATALOG[c]) for c in categories]

    gender = rng.choice(["Male", "Female"], size=N, p=[0.68, 0.32])
    subscription = np.where(
        gender == "Male", rng.choice(["Yes", "No"], size=N, p=[0.40, 0.60]), "No"
    )
    # Subscribers always get a discount; some non-subscribers do too
    discount = np.where(
        subscription == "Yes", "Yes",
        np.where(gender == "Male",
                 rng.choice(["Yes", "No"], size=N, p=[0.22, 0.78]), "No"),
    )

    df = pd.DataFrame({
        "Customer ID": np.arange(1, N + 1),
        "Age": rng.integers(18, 71, size=N),
        "Gender": gender,
        "Item Purchased": items,
        "Category": categories,
        "Purchase Amount (USD)": rng.integers(20, 101, size=N),
        "Location": rng.choice(STATES, size=N),
        "Size": rng.choice(["S", "M", "L", "XL"], size=N, p=[0.17, 0.45, 0.27, 0.11]),
        "Color": rng.choice(COLORS, size=N),
        "Season": rng.choice(["Spring", "Summer", "Fall", "Winter"], size=N),
        "Review Rating": np.round(rng.uniform(2.5, 5.0, size=N), 1),
        "Subscription Status": subscription,
        "Shipping Type": rng.choice(SHIPPING, size=N),
        "Discount Applied": discount,
        "Promo Code Used": discount,          # duplicate column on purpose
        "Previous Purchases": rng.integers(1, 51, size=N),
        "Payment Method": rng.choice(PAYMENT, size=N),
        "Frequency of Purchases": rng.choice(FREQUENCY, size=N),
    })

    # Inject 37 missing review ratings for the imputation step
    missing_idx = rng.choice(N, size=37, replace=False)
    df.loc[missing_idx, "Review Rating"] = np.nan
    return df


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "customer_shopping_behavior.csv"
    data = build()
    data.to_csv(out, index=False)
    print(f"Saved {len(data):,} rows -> {out}")
    print(f"Total revenue: ${data['Purchase Amount (USD)'].sum():,}")
