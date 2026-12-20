# Power BI build guide (about 20 minutes)

A `.pbix` file can only be created in Power BI Desktop, so this folder gives you a ready star schema and every measure to paste in.

## 1. Load the data
Home > Get data > Text/CSV, and load all five files: `fact_sales.csv`, `dim_date.csv`, `dim_product.csv`, `dim_customer.csv`, `dim_geo.csv`. Check data types: `OrderDate`/`ShipDate`/`Date` = Date; `Sales`, `Profit`, `Discount` = Decimal.

## 2. Model (Model view)
Create these one-to-many relationships (dimension on the one side, single direction):

| Dimension | Column | Fact column |
|---|---|---|
| dim_date | Date | OrderDate |
| dim_product | ProductKey | ProductKey |
| dim_geo | GeoKey | GeoKey |
| dim_customer | CustomerID | CustomerID |

Mark `dim_date` as the date table (Table tools > Mark as date table > `Date`). Sort `Month` by `MonthNum`.

## 3. Measures (New measure on fact_sales)
```DAX
Total Sales   = SUM ( fact_sales[Sales] )
Total Profit  = SUM ( fact_sales[Profit] )
Profit Margin = DIVIDE ( [Total Profit], [Total Sales] )
Order Count   = DISTINCTCOUNT ( fact_sales[OrderID] )
Avg Order Value = DIVIDE ( [Total Sales], [Order Count] )
Avg Discount  = AVERAGE ( fact_sales[Discount] )
Sales LY      = CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( dim_date[Date] ) )
Sales YoY %   = DIVIDE ( [Total Sales] - [Sales LY], [Sales LY] )
Loss Lines %  = DIVIDE ( CALCULATE ( COUNTROWS ( fact_sales ), fact_sales[Profit] < 0 ), COUNTROWS ( fact_sales ) )
Profit Color  = IF ( [Total Profit] < 0, "#C2410C", "#0F766E" )
```

## 4. Report layout (one page, 16:9)
1. **Top row, 5 cards:** Total Sales, Total Profit, Profit Margin, Order Count, Loss Lines %.
2. **Slicers (left):** Year (`dim_date[Year]`), Region (`dim_geo[Region]`), Category (`dim_product[Category]`).
3. **Line chart:** `dim_date[YearMonth]` against Total Sales and Total Profit.
4. **Clustered bar:** `dim_product[SubCategory]` by Total Profit, sorted ascending. Format > Colors > fx > Field value > `Profit Color`.
5. **Column chart:** `fact_sales[DiscountBand]` by Total Profit. This is the key insight: profit turns negative above 20% discount.
6. **Filled map or bar:** `dim_geo[State]` by Total Profit.
7. Add a text box with 3 findings from `02_analysis.ipynb`.

## 5. Publish
Home > Publish > My workspace. Share via Power BI Service. "Publish to web" needs a work/school account and tenant permission; if it is unavailable, export the report as PDF and add screenshots to the repo README.

## Check your numbers
With no filters the cards should show: Sales $2,297,201, Profit $286,397, Margin 12.5%, Orders 5,009, Loss Lines 18.7%.
