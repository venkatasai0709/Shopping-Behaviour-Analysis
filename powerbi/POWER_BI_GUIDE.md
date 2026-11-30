# Power BI Dashboard – Build Guide

This guide walks you through building the interactive dashboard in Power BI Desktop (free). It takes about 45–60 minutes. Save the result as `powerbi/Customer_Behaviour_Dashboard.pbix` and add a screenshot to `images/dashboard.png` for your GitHub README.

## 1. Connect to the data

You have two options.

**From MySQL (matches the project description):** Home → Get Data → MySQL database. Server `localhost`, database `customer_behavior`. Pick the `customer` table and click Load. If Power BI asks for a connector, install the MySQL Connector/NET from the MySQL website, then restart Power BI.

**From the CSV (quicker fallback):** Home → Get Data → Text/CSV → `data/customer_shopping_cleaned.csv` → Load.

## 2. Tidy up in Power Query (Transform Data)

1. Rename the query to `customer`.
2. Check data types: `purchase_amount` and `review_rating` as Decimal Number, `age`, `previous_purchases` and `purchase_frequency_days` as Whole Number, everything else as Text.
3. Add a sort column for age groups so they don't sort alphabetically: Add Column → Conditional Column named `age_group_order` (Young Adult = 1, Adult = 2, Middle-aged = 3, Senior = 4).
4. Close & Apply.

Back in the Data view, select `age_group`, then Column tools → Sort by column → `age_group_order`. Do the same for `customer_segment` if you want New → Returning → Loyal order (add a `segment_order` column the same way).

## 3. Create the DAX measures

Create an empty table to hold them (Home → Enter Data → name it `_Measures` → Load), then add each measure with Modeling → New Measure.

```DAX
Total Revenue = SUM ( customer[purchase_amount] )

Total Customers = DISTINCTCOUNT ( customer[customer_id] )

Avg Purchase Amount = AVERAGE ( customer[purchase_amount] )

Avg Review Rating = AVERAGE ( customer[review_rating] )

Discount Dependency Rate =
DIVIDE (
    CALCULATE ( COUNTROWS ( customer ), customer[discount_applied] = "Yes" ),
    COUNTROWS ( customer )
)

Subscription Conversion Rate =
DIVIDE (
    CALCULATE ( COUNTROWS ( customer ), customer[subscription_status] = "Yes" ),
    COUNTROWS ( customer )
)

Loyal Customer % =
DIVIDE (
    CALCULATE ( COUNTROWS ( customer ), customer[previous_purchases] > 10 ),
    COUNTROWS ( customer )
)

Revenue Share % =
DIVIDE (
    [Total Revenue],
    CALCULATE ( [Total Revenue], ALL ( customer[category] ) )
)

Subscriber Revenue =
CALCULATE ( [Total Revenue], customer[subscription_status] = "Yes" )

Discounted Revenue =
CALCULATE ( [Total Revenue], customer[discount_applied] = "Yes" )
```

Format the rate measures as Percentage (1 decimal) and the revenue measures as Currency (0 decimals) in Measure tools.

## 4. Lay out the report page

Canvas: View → Page view → Fit to page; Format page → Canvas settings → 16:9. Optionally import the theme: View → Themes → Browse for themes → `powerbi/theme.json`.

**Title bar (top):** a Text box with “Customer Shopping Behaviour Dashboard”.

**KPI cards (row 1):** six Card visuals (or the new Card visual with multiple values) showing Total Revenue, Total Customers, Avg Purchase Amount, Avg Review Rating, Discount Dependency Rate and Subscription Conversion Rate.

**Slicers (left panel):** Gender, Category, Age Group, Season, Subscription Status, Shipping Type. Use the Dropdown or Tile style to save space.

**Charts (main area):**

| Visual | Axis / Legend | Values |
|---|---|---|
| Clustered column: Revenue by Category | category | Total Revenue (data labels on) |
| Bar: Revenue by Age Group | age_group | Total Revenue |
| Donut: Customer Segments | customer_segment | Total Customers |
| Clustered bar: Top items by discount dependency | item_purchased (Top N filter = 8 by Discount Dependency Rate) | Discount Dependency Rate |
| Line + clustered column: Revenue & conversion by Season | season | Total Revenue (column), Subscription Conversion Rate (line) |
| Filled map or bar: Revenue by Location | location | Total Revenue |
| Stacked column: Subscription by Gender | gender, legend subscription_status | Total Customers |

## 5. Make it interactive (cross-filtering)

1. Click any chart, then Format → Edit interactions. For each other visual, choose **Filter** (funnel icon) so clicking a bar filters the whole page. Leave the KPI cards on Filter too so they update.
2. Select all slicers → View → Sync slicers if you add a second page.
3. Add a Reset button: Insert → Buttons → Reset, then Action → Type = Bookmark → a bookmark saved with no filters applied.
4. Optional drill-through: create a second page “Product Detail” with `item_purchased` in the Drill-through well, so users can right-click an item on page 1 and jump to its detail.
5. Tooltips: add Avg Review Rating and Revenue Share % to the Tooltips well of the category chart.

## 6. Finish and publish

Check every visual with a slicer selected to make sure KPIs respond. Save the `.pbix`, take a full-page screenshot into `images/dashboard.png`, and (optionally) File → Publish → Power BI Service to get a shareable link for your README.
