## :bust_in_silhouette:  (12/7/2026 12:14 PM)
what do I do to test my sql i just installed
## :speech_balloon: SSMS
To test your SQL Server installation in **SSMS**:

1. Open **SQL Server Management Studio 22**.
2. In **Connect to Server**:
   - **Server type:** `Database Engine`
   - **Server name:** try one of:
     - `localhost`
     - `.`
     - `localhost\SQLEXPRESS` if you installed SQL Server Express
   - **Authentication:** `Windows Authentication`
3. Select **Connect**.
4. Click **New Query** and run:
```sql
SELECT
    @@SERVERNAME AS ServerName,
    @@VERSION AS SqlServerVersion,
    DB_NAME() AS CurrentDatabase,
    SYSDATETIME() AS CurrentTime;
```

5. Click **Execute** or press **F5**.

If it succeeds, your SQL Server connection is working.

You can also verify that system databases are available:
```sql
SELECT
    name,
    state_desc,
    recovery_model_desc
FROM sys.databases
ORDER BY name;
```

You should normally see `master`, `model`, `msdb`, and `tempdb` with `ONLINE` status.

If connection fails:

- Open **Object Explorer** and check whether a server connection already exists.
- In Windows **Services**, verify that a service such as `SQL Server (MSSQLSERVER)` or `SQL Server (SQLEXPRESS)` is running.
- Try the matching server name:
  - Default instance: `localhost`
  - Express instance: `localhost\SQLEXPRESS`
- Ensure you installed the **Database Engine**, not only SSMS.

___

## :bust_in_silhouette:
acting as senior data analyst create and generate dataset for real estate analysis to cover all data analysis stages
## :speech_balloon: SSMS
Your current query only verifies the available databases. To build a realistic real-estate analysis dataset, I recommend creating a separate database named `RealEstateAnalytics`.

The dataset can cover:

- **Property master data:** property type, bedrooms, bathrooms, area, year built
- **Location:** city, state, ZIP code, neighborhood, latitude/longitude
- **Listings:** listing date, asking price, status, days on market
- **Transactions:** sale date, sale price, financing type
- **Agents and agencies**
- **Customers and buyer profiles**
- **Property expenses:** taxes, repairs, insurance, maintenance
- **Date dimension:** year, quarter, month, weekday, season

This supports the full analysis lifecycle:

1. Data quality and profiling
2. Exploratory analysis
3. Pricing and market trends
4. Time-on-market analysis
5. Agent performance
6. Neighborhood comparisons
7. Profitability and ROI
8. Customer segmentation
9. KPI dashboards
10. Advanced analysis and forecasting

Creating the database and inserting sample rows requires `CREATE`, `INSERT`, and possibly other data-modifying statements.

**Confirm that I should generate and execute a complete synthetic dataset in a new database named `RealEstateAnalytics`.**

___

## :bust_in_silhouette:
awesome, kindly
## :speech_balloon: SSMS

1. Ran sql_editor_list :white_check_mark:
1. Activation of the server 'sql-tools' failed. :negative_squared_cross_mark:
1. Ran mssql_connect_server :white_check_mark:

1. Ran mssql_execute_query :white_check_mark:
1. Ran mssql_execute_query :white_check_mark:

1. Ran mssql_execute_query :white_check_mark:
1. Ran mssql_execute_query :white_check_mark:
1. Ran mssql_execute_query :white_check_mark:
The synthetic real-estate dataset was created successfully in:
```plaintext
Server:   SOLUTION
Database: RealEstateAnalytics
```

### Generated tables

| Table | Rows |
|---|---:|
| `DimDate` | 731 |
| `DimLocation` | 12 |
| `DimAgent` | 20 |
| `DimProperty` | 250 |
| `FactListing` | 600 |
| `FactSale` | 360 |
| `FactExpense` | 750 |

The schema includes primary keys, foreign keys, indexes, dimensions, and fact tables suitable for analysis.

To connect to it in SSMS:

1. Open a new query window.
2. Select `RealEstateAnalytics` from the database dropdown.
3. Run this validation query:
```sql
USE RealEstateAnalytics;

SELECT
    l.Status,
    COUNT(*) AS ListingCount,
    AVG(l.ListPrice) AS AverageListPrice,
    AVG(l.DaysOnMarket) AS AverageDaysOnMarket
FROM dbo.FactListing AS l
GROUP BY l.Status
ORDER BY ListingCount DESC;
```

Example analysis query for sales performance:
```sql
USE RealEstateAnalytics;

SELECT
    loc.City,
    loc.Neighborhood,
    COUNT(s.SaleID) AS SaleCount,
    AVG(s.SalePrice) AS AverageSalePrice,
    AVG(l.DaysOnMarket) AS AverageDaysOnMarket
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
INNER JOIN dbo.DimProperty AS p
    ON p.PropertyID = l.PropertyID
INNER JOIN dbo.DimLocation AS loc
    ON loc.LocationID = p.LocationID
GROUP BY
    loc.City,
    loc.Neighborhood
ORDER BY AverageSalePrice DESC;
```

___

## :bust_in_silhouette:
Sold	360	508356.166666	66
Withdrawn	120	560905.500000	NULL
Active	120	543368.500000	NULL

Buda	Garlic Creek	29	554896.715517	75
Georgetown	Sun City	28	534674.895714	74
Austin	East Austin	29	521884.718275	66
Cedar Park	Lakeline	31	520309.093225	63
Austin	Downtown	32	507086.130000	63
Round Rock	Lake Creek	31	503943.944838	61
San Marcos	Rio Vista	31	503755.427096	66
Pflugerville	Falcon Pointe	29	503372.747586	71
Kyle	Plum Creek	29	494971.564137	63
Austin	Tarrytown	29	485610.995862	67
Round Rock	Brushy Creek	31	481779.243870	66
Austin	Zilker	31	463129.086451	58
## :speech_balloon: SSMS

1. Ran sql_editor_list :white_check_mark:
1. Ran sql_editor_get_grid_results :white_check_mark:
## Initial analysis

### Listing status

| Status | Count | Average List Price | Average DOM |
|---|---:|---:|---:|
| Sold | 360 | $508,356 | 66 |
| Withdrawn | 120 | $560,906 | Not applicable |
| Active | 120 | $543,369 | Not applicable |

**Observations:**

- Sold listings have the lowest average price.
- Withdrawn listings have the highest average asking price.
- Active and withdrawn listings correctly show `NULL` for days on market because the dataset only assigns DOM to sold listings.
- The 3:1 sold-to-unsold distribution is synthetic and should not be treated as a real market conversion rate.

### Neighborhood performance

- **Highest average sale price:** Buda — Garlic Creek, approximately **$554,897**
- **Second highest:** Georgetown — Sun City, approximately **$534,675**
- **Lowest average sale price:** Austin — Zilker, approximately **$463,129**
- **Fastest-selling neighborhood:** Austin — Zilker, **58 days**
- **Slowest-selling neighborhood:** Buda — Garlic Creek, **75 days**
- Sale counts are relatively balanced, ranging from **28 to 32**, so comparisons are reasonably consistent but still based on synthetic data.

The results suggest a price-versus-speed tradeoff: Garlic Creek has the highest sale price but takes longer to sell, while Zilker sells faster at a lower average price.

## Improve the query

`AVG(l.DaysOnMarket)` is currently averaging an integer, so SQL Server may return a whole number. Use decimal conversion and add price-per-square-foot and sale-to-list ratio:
```sql
USE RealEstateAnalytics;

SELECT
    loc.City,
    loc.Neighborhood,
    COUNT_BIG(s.SaleID) AS SaleCount,
    CAST(AVG(s.SalePrice) AS decimal(14, 2)) AS AverageSalePrice,
    CAST(AVG(CAST(l.DaysOnMarket AS decimal(10, 2))) AS decimal(10, 2))
        AS AverageDaysOnMarket,
    CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet, 0)) AS decimal(12, 2))
        AS AverageSalePricePerSqFt,
    CAST(AVG(s.SalePrice / NULLIF(l.ListPrice, 0) * 100) AS decimal(6, 2))
        AS AverageSaleToListPercent
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
INNER JOIN dbo.DimProperty AS p
    ON p.PropertyID = l.PropertyID
INNER JOIN dbo.DimLocation AS loc
    ON loc.LocationID = p.LocationID
GROUP BY
    loc.City,
    loc.Neighborhood
ORDER BY
    AverageSalePrice DESC;
```

This adds two important KPIs:

- **Average sale price per square foot**
- **Average percentage of list price achieved**

___

## :bust_in_silhouette:
Buda	Garlic Creek	29	554896.72	75.00	250.52	103.48
Georgetown	Sun City	28	534674.90	74.71	307.40	101.57
Austin	East Austin	29	521884.72	66.59	264.25	97.55
Cedar Park	Lakeline	31	520309.09	63.45	332.26	99.52
Austin	Downtown	32	507086.13	63.69	355.24	100.56
Round Rock	Lake Creek	31	503943.94	61.84	252.40	97.52
San Marcos	Rio Vista	31	503755.43	66.84	246.05	102.52
Pflugerville	Falcon Pointe	29	503372.75	71.59	320.27	100.48
Kyle	Plum Creek	29	494971.56	63.17	362.85	99.52
Austin	Tarrytown	29	485611.00	67.59	241.13	96.48
Round Rock	Brushy Creek	31	481779.24	66.71	303.50	98.52
Austin	Zilker	31	463129.09	58.45	274.27	96.45
## :speech_balloon: SSMS
## KPI interpretation

| Metric | Best result | Lowest result |
|---|---|---|
| Average sale price | Garlic Creek — **$554,896.72** | Zilker — **$463,129.09** |
| Average days on market | Zilker — **58.45 days** | Garlic Creek — **75 days** |
| Price per square foot | Plum Creek — **$362.85** | Tarrytown — **$241.13** |
| Sale-to-list percentage | Downtown — **100.56%** | Zilker — **96.45%** |

### Key findings

- **Garlic Creek** has the highest average sale price but also the longest selling time, suggesting higher-priced properties may require more time to sell.
- **Zilker** sells fastest, but at the lowest average sale price and lowest sale-to-list percentage.
- **Plum Creek** has the highest value density at **$362.85 per square foot**, despite ranking only ninth by total sale price.
- **Downtown** is the strongest pricing market: sellers achieve approximately **100.56% of list price**.
- **Tarrytown** has a relatively low price per square foot and achieves only **96.48% of asking price**.
- The results show that total sale price alone is not enough to evaluate market performance. Price per square foot, days on market, and sale-to-list percentage provide additional insight.

### Suggested market segments

- **Premium but slower:** Garlic Creek, Sun City
- **Fast-moving:** Zilker, Plum Creek, Downtown
- **Strong value density:** Plum Creek, Downtown, Lakeline
- **Negotiation-heavy markets:** Zilker, Tarrytown, East Austin

Because this is synthetic data, the patterns are useful for practicing analysis but should not be interpreted as actual market conditions.

A useful next step is a monthly trend analysis to identify whether prices and days on market are improving or deteriorating over time.

___

## :bust_in_silhouette:
what next?
## :speech_balloon: SSMS
The next step is **time-based market analysis**. Your current query compares neighborhoods; now measure how prices, volume, and selling speed change by month.

## 1. Monthly market trend

Use `CloseDate` for sales trends:
```sql
USE RealEstateAnalytics;

SELECT
    DATEFROMPARTS(YEAR(s.CloseDate), MONTH(s.CloseDate), 1) AS SaleMonth,
    COUNT_BIG(*) AS SaleCount,
    CAST(AVG(s.SalePrice) AS decimal(14, 2)) AS AverageSalePrice,
    CAST(MIN(s.SalePrice) AS decimal(14, 2)) AS MinimumSalePrice,
    CAST(MAX(s.SalePrice) AS decimal(14, 2)) AS MaximumSalePrice,
    CAST(AVG(CAST(l.DaysOnMarket AS decimal(10, 2))) AS decimal(10, 2))
        AS AverageDaysOnMarket,
    CAST(AVG(s.SalePrice / NULLIF(l.ListPrice, 0) * 100) AS decimal(6, 2))
        AS AverageSaleToListPercent
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
GROUP BY
    DATEFROMPARTS(YEAR(s.CloseDate), MONTH(s.CloseDate), 1)
ORDER BY
    SaleMonth;
```

Analyze:

- Are monthly sales increasing or decreasing?
- Are prices trending upward?
- Are properties taking longer to sell?
- Are buyers paying above or below asking price?

## 2. Then perform these analyses

### Agent performance

Compare agents by sales volume, revenue, price, and DOM.

### Property-type analysis

Compare condos, ranches, townhouses, and single-family homes.

### Profitability analysis

Calculate sale revenue minus taxes, insurance, and maintenance expenses.

### Data-quality analysis

Check for:

- Missing values
- Duplicate sales
- Invalid dates
- Sale prices below zero
- Sale dates before listing dates
- Listings without matching properties

### Dashboard KPIs

Recommended dashboard cards:

- Total sales
- Total sales revenue
- Average sale price
- Average days on market
- Average sale-to-list percentage
- Top neighborhood
- Top-performing agent
- Price per square foot

The monthly trend query is the best immediate next step because it adds the time dimension to your current neighborhood analysis.

___

## :bust_in_silhouette:
what is next?
## :speech_balloon: SSMS
Next, run a **monthly sales trend analysis**. Keep the current query as your neighborhood analysis, then open a new query window and execute:
```sql
USE RealEstateAnalytics;

SELECT
    DATEFROMPARTS(YEAR(s.CloseDate), MONTH(s.CloseDate), 1) AS SaleMonth,
    COUNT_BIG(*) AS SaleCount,
    CAST(AVG(s.SalePrice) AS decimal(14, 2)) AS AverageSalePrice,
    CAST(AVG(CAST(l.DaysOnMarket AS decimal(10, 2))) AS decimal(10, 2))
        AS AverageDaysOnMarket,
    CAST(AVG(s.SalePrice / NULLIF(l.ListPrice, 0) * 100) AS decimal(6, 2))
        AS AverageSaleToListPercent
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
GROUP BY
    DATEFROMPARTS(YEAR(s.CloseDate), MONTH(s.CloseDate), 1)
ORDER BY
    SaleMonth;
```

Then review:

- Monthly sales volume
- Average sale price
- Average days on market
- Percentage of asking price achieved

After that, continue in this order:

1. **Agent performance**
2. **Property-type performance**
3. **Expense and profitability analysis**
4. **Data-quality checks**
5. **Dashboard KPI queries**

For the next result, paste the monthly output. It can then be interpreted for trends and seasonality.

___

## :bust_in_silhouette:
2023-06-01	10	675155.52	107.90	100.30
2023-08-01	27	503807.47	89.00	99.00
2023-09-01	27	505813.23	44.00	99.78
2023-11-01	27	496843.01	79.00	99.67
2023-12-01	27	481616.52	74.00	99.56
2024-02-01	27	469821.48	29.00	99.00
2024-03-01	27	538834.70	104.00	99.78
2024-05-01	27	526742.24	59.00	99.67
2024-06-01	27	526941.67	54.00	99.56
2024-08-01	27	510072.53	89.00	99.00
2024-09-01	27	502500.61	44.00	99.78
2024-11-01	27	493534.07	79.00	99.67
2024-12-01	27	478311.27	74.00	99.56
2025-01-01	26	477970.63	29.81	99.19
## :speech_balloon: SSMS
## Monthly trend interpretation

- **Highest average sale price:** June 2023 — **$675,155.52**
- **Lowest average sale price:** February 2024 — **$469,821.48**
- Prices generally fluctuate between **$470,000 and $540,000** after June 2023.
- **Highest average DOM:** June 2023 — **107.90 days**
- **Lowest average DOM:** February 2024 — **29 days**
- Sale-to-list performance remains stable, ranging from **99.00% to 100.30%**.
- Most months have **27 sales**, indicating that the synthetic data-generation pattern is influencing the results.

### Important data observation

Several months are absent, including:

- July 2023
- October 2023
- January 2024
- April 2024
- July 2024
- October 2024

This does not necessarily mean there were zero sales. The generated dataset may simply contain no closing dates in those months. A production analysis should use a calendar table to display zero-activity months explicitly.

The repeating values for sales count, DOM, and sale-to-list percentage also indicate that this is synthetic data rather than naturally varying market data.

## Next analysis: agent performance

Run this query next:
```sql
USE RealEstateAnalytics;

SELECT
    a.AgentName,
    a.AgencyName,
    COUNT_BIG(s.SaleID) AS SaleCount,
    CAST(SUM(s.SalePrice) AS decimal(16, 2)) AS TotalSalesRevenue,
    CAST(AVG(s.SalePrice) AS decimal(14, 2)) AS AverageSalePrice,
    CAST(AVG(CAST(l.DaysOnMarket AS decimal(10, 2))) AS decimal(10, 2))
        AS AverageDaysOnMarket,
    CAST(AVG(s.SalePrice / NULLIF(l.ListPrice, 0) * 100) AS decimal(6, 2))
        AS AverageSaleToListPercent
FROM dbo.DimAgent AS a
INNER JOIN dbo.FactListing AS l
    ON l.AgentID = a.AgentID
INNER JOIN dbo.FactSale AS s
    ON s.ListingID = l.ListingID
GROUP BY
    a.AgentName,
    a.AgencyName
ORDER BY
    TotalSalesRevenue DESC;
```

This identifies agents with the highest sales revenue, volume, pricing performance, and selling speed.

___

## :bust_in_silhouette:
Agent 17	Capital Keys Realty	30	19518908.30	650630.28	75.00	99.00
Agent 15	Bluebonnet Realty	30	18850081.50	628336.05	73.00	101.00
Agent 16	Lone Star Homes	30	18806162.80	626872.09	74.00	98.00
Agent 12	Bluebonnet Realty	30	16743411.60	558113.72	70.00	98.00
Agent 11	Capital Keys Realty	30	16724509.10	557483.64	69.00	101.00
Agent 10	Lone Star Homes	30	16042808.00	534760.27	68.00	100.00
Agent 7	Lone Star Homes	30	14609212.70	486973.76	65.00	101.00
Agent 6	Bluebonnet Realty	30	13938456.00	464615.20	64.00	100.00
Agent 5	Capital Keys Realty	30	13278221.50	442607.38	63.00	99.00
Agent 2	Capital Keys Realty	30	11834416.00	394480.53	60.00	100.00
Agent 1	Lone Star Homes	30	11195225.90	373174.20	59.00	99.00
Agent 20	Capital Keys Realty	30	10578026.00	352600.87	58.00	98.00
## :speech_balloon: SSMS
## Agent performance analysis

- **Highest total revenue:** Agent 17 — **$19.52 million**
- **Highest average sale price:** Agent 17 — **$650,630**
- **Best sale-to-list performance:** Agents 15, 11, and 7 — **101%**
- **Fastest average selling time:** Agent 20 — **58 days**
- **Slowest average selling time:** Agent 17 — **75 days**

### Key interpretation

Every listed agent completed exactly **30 sales**, so total revenue is primarily determined by average sale price rather than sales volume.

- Agent 17 generates the most revenue but has the longest average DOM.
- Agent 20 sells faster but has a much lower average sale price.
- Agent 15 combines strong revenue with the best sale-to-list result.
- Agents 15, 11, and 7 appear strongest at achieving or exceeding asking price.
- The data contains only 12 of the 20 agents because the synthetic listing pattern did not produce sold listings for the remaining agents.

## Next analysis: property type performance

Run:
```sql
USE RealEstateAnalytics;

SELECT
    p.PropertyType,
    COUNT_BIG(s.SaleID) AS SaleCount,
    CAST(SUM(s.SalePrice) AS decimal(16, 2)) AS TotalSalesRevenue,
    CAST(AVG(s.SalePrice) AS decimal(14, 2)) AS AverageSalePrice,
    CAST(AVG(CAST(p.SquareFeet AS decimal(12, 2))) AS decimal(12, 2))
        AS AverageSquareFeet,
    CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet, 0)) AS decimal(12, 2))
        AS AverageSalePricePerSqFt,
    CAST(AVG(CAST(l.DaysOnMarket AS decimal(10, 2))) AS decimal(10, 2))
        AS AverageDaysOnMarket,
    CAST(AVG(s.SalePrice / NULLIF(l.ListPrice, 0) * 100) AS decimal(6, 2))
        AS AverageSaleToListPercent
FROM dbo.DimProperty AS p
INNER JOIN dbo.FactListing AS l
    ON l.PropertyID = p.PropertyID
INNER JOIN dbo.FactSale AS s
    ON s.ListingID = l.ListingID
GROUP BY
    p.PropertyType
ORDER BY
    TotalSalesRevenue DESC;
```

This will show which property types generate the most revenue, sell fastest, and provide the highest value per square foot.

___

## :bust_in_silhouette:
Townhouse	120	62705948.60	522549.57	1962.50	297.33	67.50	99.50
Single Family	120	60664353.80	505536.28	1931.25	298.22	66.50	99.50
Condo	120	58749137.00	489576.14	1981.25	282.54	65.50	99.50
## :speech_balloon: SSMS
## Property-type analysis

| Property Type | Sales | Avg Sale Price | Price/Sq. Ft. | Avg DOM |
|---|---:|---:|---:|---:|
| Townhouse | 120 | $522,549.57 | $297.33 | 67.50 |
| Single Family | 120 | $505,536.28 | **$298.22** | 66.50 |
| Condo | 120 | $489,576.14 | $282.54 | **65.50** |

### Findings

- **Townhouses** generate the highest total revenue and average sale price.
- **Single-family homes** have the highest price per square foot.
- **Condos** sell fastest, averaging **65.5 days**, but have the lowest average price.
- All property types have the same number of sales, so revenue differences are driven by sale price.
- Only three property types appear because of the synthetic data-generation pattern. `Multi-Family` and `Ranch` exist in `DimProperty`, but their sold listings were not represented in this result.

## Next analysis: estimated profitability

Run this query:
```sql
USE RealEstateAnalytics;

WITH PropertyExpenses AS
(
    SELECT
        PropertyID,
        SUM(Amount) AS TotalPropertyExpense
    FROM dbo.FactExpense
    GROUP BY PropertyID
),
SaleProfit AS
(
    SELECT
        s.SaleID,
        p.PropertyType,
        s.SalePrice,
        COALESCE(pe.TotalPropertyExpense, 0) AS TotalPropertyExpense,
        s.SalePrice - COALESCE(pe.TotalPropertyExpense, 0) AS EstimatedGrossProfit
    FROM dbo.FactSale AS s
    INNER JOIN dbo.FactListing AS l
        ON l.ListingID = s.ListingID
    INNER JOIN dbo.DimProperty AS p
        ON p.PropertyID = l.PropertyID
    LEFT JOIN PropertyExpenses AS pe
        ON pe.PropertyID = p.PropertyID
)
SELECT
    PropertyType,
    COUNT_BIG(*) AS SaleCount,
    CAST(SUM(SalePrice) AS decimal(16, 2)) AS TotalSalesRevenue,
    CAST(SUM(TotalPropertyExpense) AS decimal(16, 2)) AS TotalExpenses,
    CAST(SUM(EstimatedGrossProfit) AS decimal(16, 2)) AS EstimatedGrossProfit,
    CAST(AVG(EstimatedGrossProfit) AS decimal(14, 2)) AS AverageGrossProfit,
    CAST(
        SUM(EstimatedGrossProfit) / NULLIF(SUM(SalePrice), 0) * 100
        AS decimal(6, 2)
    ) AS EstimatedProfitMarginPercent
FROM SaleProfit
GROUP BY PropertyType
ORDER BY EstimatedGrossProfit DESC;
```

This estimates profitability by property type. It is a practice metric because the generated expense data is not a complete real-world cost model.

___

## :bust_in_silhouette:
Townhouse	120	62705948.60	400875.00	62305073.60	519208.95	99.36
Single Family	120	60664353.80	400800.00	60263553.80	502196.28	99.34
Condo	120	58749137.00	403650.00	58345487.00	486212.39	99.31
## :speech_balloon: SSMS
## Profitability results

| Property Type | Total Revenue | Total Expenses | Estimated Profit | Margin |
|---|---:|---:|---:|---:|
| Townhouse | $62.71M | $400,875 | **$62.31M** | **99.36%** |
| Single Family | $60.66M | $400,800 | $60.26M | 99.34% |
| Condo | $58.75M | $403,650 | $58.35M | 99.31% |

### Findings

- **Townhouses** generate the highest total revenue and estimated profit.
- **Condos** have the highest expenses and lowest margin.
- All margins are approximately **99%**, which is unrealistically high for real-estate profitability.
- The expense data is very small relative to sale revenue and excludes mortgage interest, commissions, closing costs, repairs, vacancies, and management fees.

### Important modeling issue

`FactExpense` is recorded at the property level, but the query subtracts the full property expense from every sale associated with that property. If a property has multiple sales, expenses may be counted repeatedly.

For a more accurate transaction-level estimate, allocate each property's expenses across its sales:
```sql
WITH PropertyExpenses AS
(
    SELECT
        PropertyID,
        SUM(Amount) AS TotalPropertyExpense
    FROM dbo.FactExpense
    GROUP BY PropertyID
),
PropertySales AS
(
    SELECT
        l.PropertyID,
        COUNT_BIG(*) AS PropertySaleCount
    FROM dbo.FactSale AS s
    INNER JOIN dbo.FactListing AS l
        ON l.ListingID = s.ListingID
    GROUP BY l.PropertyID
),
SaleProfit AS
(
    SELECT
        s.SaleID,
        p.PropertyType,
        s.SalePrice,
        COALESCE(pe.TotalPropertyExpense / NULLIF(ps.PropertySaleCount, 0), 0)
            AS AllocatedExpense,
        s.SalePrice
            - COALESCE(pe.TotalPropertyExpense / NULLIF(ps.PropertySaleCount, 0), 0)
            AS EstimatedGrossProfit
    FROM dbo.FactSale AS s
    INNER JOIN dbo.FactListing AS l
        ON l.ListingID = s.ListingID
    INNER JOIN dbo.DimProperty AS p
        ON p.PropertyID = l.PropertyID
    LEFT JOIN PropertyExpenses AS pe
        ON pe.PropertyID = p.PropertyID
    LEFT JOIN PropertySales AS ps
        ON ps.PropertyID = p.PropertyID
)
SELECT
    PropertyType,
    COUNT_BIG(*) AS SaleCount,
    CAST(SUM(SalePrice) AS decimal(16, 2)) AS TotalSalesRevenue,
    CAST(SUM(AllocatedExpense) AS decimal(16, 2)) AS AllocatedExpenses,
    CAST(SUM(EstimatedGrossProfit) AS decimal(16, 2)) AS EstimatedGrossProfit,
    CAST(AVG(EstimatedGrossProfit) AS decimal(14, 2)) AS AverageGrossProfit,
    CAST(
        SUM(EstimatedGrossProfit) / NULLIF(SUM(SalePrice), 0) * 100
        AS decimal(6, 2)
    ) AS EstimatedProfitMarginPercent
FROM SaleProfit
GROUP BY PropertyType
ORDER BY EstimatedGrossProfit DESC;
```

The next major stage should be **data-quality validation**, followed by creating a KPI summary suitable for a dashboard.

___

## :bust_in_silhouette:
Townhouse	120	62705948.60	167050.00	62538898.60	521157.49	99.73
Single Family	120	60664353.80	167125.00	60497228.80	504143.57	99.72
Condo	120	58749137.00	168100.00	58581037.00	488175.31	99.71
## :speech_balloon: SSMS
## Corrected profitability results

| Property Type | Allocated Expenses | Estimated Profit | Margin |
|---|---:|---:|---:|
| Townhouse | $167,050 | **$62.54M** | **99.73%** |
| Single Family | $167,125 | $60.50M | 99.72% |
| Condo | $168,100 | $58.58M | 99.71% |

### Interpretation

- **Townhouses** remain the most profitable category by total revenue and estimated profit.
- Expense allocation reduced expenses substantially and corrected the repeated-expense issue.
- Margins remain above **99%**, which confirms that the synthetic expense values are too small for realistic profitability analysis.
- Condo expenses are highest, producing the lowest margin.
- Use this result for SQL practice, not as a real investment model.

## Next step: data-quality validation

Run this query:
```sql
USE RealEstateAnalytics;

SELECT
    'Listings with invalid prices' AS IssueType,
    COUNT_BIG(*) AS IssueCount
FROM dbo.FactListing
WHERE ListPrice <= 0

UNION ALL

SELECT
    'Sales with invalid prices',
    COUNT_BIG(*)
FROM dbo.FactSale
WHERE SalePrice <= 0

UNION ALL

SELECT
    'Sales closing before contract',
    COUNT_BIG(*)
FROM dbo.FactSale
WHERE CloseDate < ContractDate

UNION ALL

SELECT
    'Contracts before listings',
    COUNT_BIG(*)
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
WHERE s.ContractDate < l.ListDate

UNION ALL

SELECT
    'Sold listings without days on market',
    COUNT_BIG(*)
FROM dbo.FactListing
WHERE Status = 'Sold'
  AND DaysOnMarket IS NULL

UNION ALL

SELECT
    'Negative or zero expenses',
    COUNT_BIG(*)
FROM dbo.FactExpense
WHERE Amount <= 0

UNION ALL

SELECT
    'Properties without a location',
    COUNT_BIG(*)
FROM dbo.DimProperty AS p
LEFT JOIN dbo.DimLocation AS loc
    ON loc.LocationID = p.LocationID
WHERE loc.LocationID IS NULL;
```

A clean dataset should return an `IssueCount` of **0** for every validation category. After this, the next stage is to create a consolidated KPI query for dashboard reporting.

___

## :bust_in_silhouette:
Listings with invalid prices	0
Sales with invalid prices	0
Sales closing before contract	0
Contracts before listings	0
Sold listings without days on market	0
Negative or zero expenses	0
Properties without a location	0
## :speech_balloon: SSMS
All validation checks returned **0 issues**, so the dataset passes the current quality checks.

## Next step: create a dashboard KPI result set

Run this query to produce a single summary row:
```sql
USE RealEstateAnalytics;

WITH ListingKPIs AS
(
    SELECT
        COUNT_BIG(*) AS TotalListings,
        SUM(CASE WHEN Status = 'Sold' THEN 1 ELSE 0 END) AS SoldListings,
        SUM(CASE WHEN Status = 'Active' THEN 1 ELSE 0 END) AS ActiveListings,
        SUM(CASE WHEN Status = 'Withdrawn' THEN 1 ELSE 0 END) AS WithdrawnListings,
        CAST(AVG(ListPrice) AS decimal(14, 2)) AS AverageListPrice,
        CAST(AVG(CASE
            WHEN Status = 'Sold'
            THEN CAST(DaysOnMarket AS decimal(10, 2))
        END) AS decimal(10, 2)) AS AverageDaysOnMarket
    FROM dbo.FactListing
),
SalesKPIs AS
(
    SELECT
        COUNT_BIG(*) AS TotalSales,
        CAST(SUM(SalePrice) AS decimal(16, 2)) AS TotalSalesRevenue,
        CAST(AVG(SalePrice) AS decimal(14, 2)) AS AverageSalePrice,
        CAST(AVG(SalePrice / NULLIF(l.ListPrice, 0) * 100)
            AS decimal(6, 2)) AS AverageSaleToListPercent
    FROM dbo.FactSale AS s
    INNER JOIN dbo.FactListing AS l
        ON l.ListingID = s.ListingID
),
ExpenseKPIs AS
(
    SELECT
        CAST(SUM(Amount) AS decimal(16, 2)) AS TotalExpenses
    FROM dbo.FactExpense
)
SELECT
    l.TotalListings,
    l.SoldListings,
    l.ActiveListings,
    l.WithdrawnListings,
    s.TotalSales,
    CAST(l.SoldListings * 100.0 / NULLIF(l.TotalListings, 0)
        AS decimal(6, 2)) AS SaleConversionPercent,
    l.AverageListPrice,
    s.AverageSalePrice,
    s.TotalSalesRevenue,
    e.TotalExpenses,
    CAST(s.TotalSalesRevenue - e.TotalExpenses
        AS decimal(16, 2)) AS EstimatedNetRevenue,
    l.AverageDaysOnMarket,
    s.AverageSaleToListPercent
FROM ListingKPIs AS l
CROSS JOIN SalesKPIs AS s
CROSS JOIN ExpenseKPIs AS e;
```

Use the result for dashboard cards:

- Total listings
- Sold listings
- Active listings
- Sales conversion rate
- Total sales revenue
- Average sale price
- Average days on market
- Average sale-to-list percentage
- Total expenses
- Estimated net revenue

The next analytical visual should be a **monthly sales trend**, followed by neighborhood and agent rankings.

___

## :bust_in_silhouette:
600	360	120	120	360	60.00	525868.50	505887.33	182119439.40	836150.00	181283289.40	66.50	99.50
## :speech_balloon: SSMS
## Dashboard KPI interpretation

| KPI | Result |
|---|---:|
| Total listings | 600 |
| Sold listings | 360 |
| Active listings | 120 |
| Withdrawn listings | 120 |
| Total sales | 360 |
| Sale conversion rate | **60.00%** |
| Average list price | $525,868.50 |
| Average sale price | $505,887.33 |
| Total sales revenue | **$182,119,439.40** |
| Total expenses | $836,150.00 |
| Estimated net revenue | **$181,283,289.40** |
| Average days on market | 66.50 |
| Average sale-to-list percentage | 99.50% |

### Key insights

- The dataset has a **60% listing-to-sale conversion rate**.
- Properties take an average of **66.5 days** to sell.
- Sellers achieve **99.5% of the listing price** on average.
- Total sales revenue is approximately **$182.12 million**.
- Expenses represent only about **0.46% of sales revenue**, so the estimated net revenue is not a realistic profit measure.
- The average list price and average sale price are based on different populations: all listings versus sold listings. Use `AverageSaleToListPercent` for pricing performance.

## You have completed the core analysis stages

1. Dataset creation
2. Neighborhood analysis
3. Monthly trend analysis
4. Agent performance
5. Property-type analysis
6. Profitability estimation
7. Data-quality validation
8. Executive KPI summary

The next stage is **dashboard presentation**. Recommended visuals:

- KPI cards for the summary values
- Line chart for monthly sales revenue
- Bar chart for neighborhood average sale price
- Bar chart for agent revenue
- Column chart for property-type performance
- Donut chart for listing status
- Scatter plot comparing days on market with sale price

For a production model, the next technical improvement would be adding a proper expense model with commissions, taxes, repairs, financing costs, and closing costs.

___

## :bust_in_silhouette:
what are the steps to achieve this:
The next stage is dashboard presentation.

For a production model, the next technical improvement would be adding a proper expense model with commissions, taxes, repairs, financing costs, and closing costs.
## :speech_balloon: SSMS
## Part 1: Build the dashboard

SSMS is useful for preparing data, but dashboard visuals are typically built in **Power BI** or **Excel**.

### Step 1: Create dashboard-ready queries

Prepare separate result sets for:

- Executive KPIs
- Monthly sales trends
- Neighborhood performance
- Agent performance
- Property-type performance
- Listing status
- Expenses and profitability

Your current KPI query can be the executive summary dataset.

### Step 2: Connect Power BI to SQL Server

In Power BI Desktop:

1. Select **Get data**.
2. Choose **SQL Server**.
3. Enter:
   - **Server:** `SOLUTION`
   - **Database:** `RealEstateAnalytics`
4. Choose **Import** for reporting or **DirectQuery** for near-real-time data.
5. Select the required tables or SQL queries.
6. Load the data.

### Step 3: Create dashboard visuals

Recommended layout:

#### KPI cards

- Total listings
- Sold listings
- Sale conversion percentage
- Total sales revenue
- Average sale price
- Average days on market
- Average sale-to-list percentage
- Estimated profit

#### Charts

- Monthly revenue: line chart
- Sales by neighborhood: bar chart
- Agent revenue: ranked bar chart
- Property type performance: clustered column chart
- Listing status: donut chart
- Sale price versus days on market: scatter chart

#### Filters

Add slicers for:

- Year
- Month
- City
- Neighborhood
- Agent
- Property type
- Listing status

---

# Part 2: Improve the expense model

The current `FactExpense` table stores only:

- Property
- Date
- Expense type
- Amount

For production analysis, add expenses at the correct business grain.

## Recommended expense categories

| Category | Examples | Best relationship |
|---|---|---|
| Commission | Agent commission, agency fee | Sale |
| Taxes | Property tax, transfer tax | Property or sale |
| Repairs | Renovation, plumbing, electrical | Property |
| Financing | Interest, loan fees, points | Sale or property |
| Closing costs | Title, inspection, legal fees | Sale |
| Insurance | Property insurance | Property |
| Maintenance | Landscaping, cleaning, utilities | Property |

## Step 1: Add a sale-level cost table

A separate table prevents transaction costs from being incorrectly applied to every listing:
```sql
CREATE TABLE dbo.FactTransactionCost
(
    TransactionCostID int IDENTITY(1,1) NOT NULL
        CONSTRAINT PK_FactTransactionCost PRIMARY KEY,
    SaleID int NOT NULL
        CONSTRAINT FK_FactTransactionCost_Sale
        REFERENCES dbo.FactSale(SaleID),
    CostDate date NOT NULL,
    CostCategory varchar(30) NOT NULL,
    CostDescription varchar(200) NULL,
    Amount decimal(14, 2) NOT NULL,
    PaidBy varchar(30) NOT NULL,
    CONSTRAINT CK_FactTransactionCost_Amount
        CHECK (Amount >= 0)
);
```

Typical `CostCategory` values:
```plaintext
Commission
Closing
Financing
TransferTax
Inspection
Legal
```

## Step 2: Add property-level operating costs

Your existing `FactExpense` table can be improved with a category constraint:
```sql
ALTER TABLE dbo.FactExpense
ADD CostClassification varchar(30) NOT NULL
    CONSTRAINT DF_FactExpense_CostClassification
    DEFAULT ('Operating');
```

Possible classifications:
```plaintext
Operating
CapitalImprovement
Tax
Insurance
Maintenance
Repair
```

## Step 3: Populate realistic expense formulas

Example assumptions for synthetic data:

- Commission: `5.5%` of sale price
- Closing costs: `1.5%` of sale price
- Financing costs: `2%` of sale price
- Transfer tax: `0.5%` of sale price
- Repairs: fixed amount based on property type
- Insurance: annual property-level amount
- Property tax: annual amount based on assessed value

For example, transaction costs could be modeled as:
```sql
SELECT
    s.SaleID,
    s.SalePrice * 0.055 AS CommissionCost,
    s.SalePrice * 0.015 AS ClosingCost,
    s.SalePrice * 0.020 AS FinancingCost,
    s.SalePrice * 0.005 AS TransferTax
FROM dbo.FactSale AS s;
```

These are calculation examples only; do not execute them as inserts without reviewing the assumptions.

## Step 4: Calculate realistic profitability

Use sale-level costs and property-level costs separately:
```sql
WITH SaleCosts AS
(
    SELECT
        SaleID,
        SUM(Amount) AS TotalTransactionCosts
    FROM dbo.FactTransactionCost
    GROUP BY SaleID
),
PropertyCosts AS
(
    SELECT
        PropertyID,
        SUM(Amount) AS TotalPropertyCosts
    FROM dbo.FactExpense
    GROUP BY PropertyID
)
SELECT
    s.SaleID,
    p.PropertyType,
    s.SalePrice,
    COALESCE(sc.TotalTransactionCosts, 0) AS TransactionCosts,
    COALESCE(pc.TotalPropertyCosts, 0) AS PropertyCosts,
    s.SalePrice
        - COALESCE(sc.TotalTransactionCosts, 0)
        - COALESCE(pc.TotalPropertyCosts, 0) AS EstimatedNetProfit
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
INNER JOIN dbo.DimProperty AS p
    ON p.PropertyID = l.PropertyID
LEFT JOIN SaleCosts AS sc
    ON sc.SaleID = s.SaleID
LEFT JOIN PropertyCosts AS pc
    ON pc.PropertyID = p.PropertyID;
```

## Part 3: Production workflow

Use this order:

1. Define business metrics and assumptions.
2. Add sale-level transaction costs.
3. Classify property-level operating costs.
4. Validate dates, amounts, and relationships.
5. Create profitability queries.
6. Create dashboard-ready views or queries.
7. Connect Power BI to SQL Server.
8. Add KPI cards, trends, rankings, and filters.
9. Validate dashboard totals against SQL queries.
10. Document assumptions such as commission rates and expense allocation rules.

Creating the new table or altering the existing schema requires explicit execution approval before running those statements.

___

## :bust_in_silhouette:
proceed to Part 3
## :speech_balloon: SSMS
## Part 3: Production workflow

### Step 1: Verify the transaction-cost table

Your profitability query depends on `dbo.FactTransactionCost`. Check whether it exists:
```sql
USE RealEstateAnalytics;

SELECT
    OBJECT_ID(N'dbo.FactTransactionCost', N'U') AS TransactionCostTableID;
```

Interpretation:

- A numeric ID means the table exists.
- `NULL` means the table has not been created yet, and the profitability query will fail.

### Step 2: Validate the current source tables
```sql
SELECT
    t.name AS TableName,
    SUM(p.rows) AS RowCount
FROM sys.tables AS t
INNER JOIN sys.partitions AS p
    ON p.object_id = t.object_id
   AND p.index_id IN (0, 1)
WHERE t.name IN
(
    'DimDate',
    'DimLocation',
    'DimAgent',
    'DimProperty',
    'FactListing',
    'FactSale',
    'FactExpense',
    'FactTransactionCost'
)
GROUP BY
    t.name
ORDER BY
    t.name;
```

### Step 3: Validate KPI totals

Use the following totals as dashboard validation controls:

- Listings: `600`
- Sold listings: `360`
- Active listings: `120`
- Withdrawn listings: `120`
- Sales revenue: `$182,119,439.40`
- Average days on market: `66.50`
- Sale-to-list percentage: `99.50%`

The dashboard should match these values before adding filters or visualizations.

### Step 4: Prepare Power BI

1. Open **Power BI Desktop**.
2. Select **Get data** → **SQL Server**.
3. Enter:
   - Server: `SOLUTION`
   - Database: `RealEstateAnalytics`
4. Select **Import**.
5. Load:
   - `DimDate`
   - `DimLocation`
   - `DimAgent`
   - `DimProperty`
   - `FactListing`
   - `FactSale`
   - `FactExpense`
   - `FactTransactionCost`, if it exists.

### Step 5: Create relationships

Define these relationships:
```plaintext
DimLocation.LocationID  → DimProperty.LocationID
DimProperty.PropertyID  → FactListing.PropertyID
DimAgent.AgentID        → FactListing.AgentID
FactListing.ListingID   → FactSale.ListingID
DimProperty.PropertyID  → FactExpense.PropertyID
FactSale.SaleID         → FactTransactionCost.SaleID
DimDate.FullDate        → FactListing.ListDate
DimDate.FullDate        → FactSale.CloseDate
```

Use one-to-many relationships from dimensions to fact tables.

### Step 6: Build the report pages

#### Executive Summary

- Total listings
- Total sales
- Conversion percentage
- Sales revenue
- Average sale price
- Average DOM
- Sale-to-list percentage

#### Market Analysis

- Monthly revenue trend
- Average price by neighborhood
- Price per square foot
- Sale volume by city

#### Agent Performance

- Revenue by agent
- Sales count by agent
- Average DOM by agent
- Sale-to-list percentage by agent

#### Profitability

- Revenue
- Transaction costs
- Property costs
- Estimated net profit
- Profit margin by property type

### Step 7: Validate the dashboard

Compare each Power BI card with a SQL result set. Validate:

- Date filters
- City and neighborhood filters
- Agent filters
- Property-type filters
- Revenue totals
- Expense totals
- Profit calculations

Do not use the profitability page until `FactTransactionCost` exists and contains data. Creating and populating that table requires separate schema and data-modification statements.

___

## :bust_in_silhouette:
Msg 156, Level 15, State 1, Line 3
Incorrect syntax near the keyword 'RowCount'.

Completion time: 2026-12-08T10:54:42.7523556+01:00
## :speech_balloon: SSMS
`RowCount` is being interpreted as a reserved or conflicting identifier in this context. Rename the alias to `RowsInTable`.

Use:
```sql
USE RealEstateAnalytics;

SELECT
    t.name AS TableName,
    SUM(p.rows) AS RowsInTable
FROM sys.tables AS t
INNER JOIN sys.partitions AS p
    ON p.object_id = t.object_id
   AND p.index_id IN (0, 1)
WHERE t.name IN
(
    'DimDate',
    'DimLocation',
    'DimAgent',
    'DimProperty',
    'FactListing',
    'FactSale',
    'FactExpense',
    'FactTransactionCost'
)
GROUP BY
    t.name
ORDER BY
    t.name;
```

Alternatively, bracket the original alias:
```sql
SUM(p.rows) AS [RowCount]
```

`RowsInTable` is preferable because it avoids ambiguity. If `FactTransactionCost` does not appear in the results, that table has not been created yet.

___

## :bust_in_silhouette:
DimAgent	20
DimDate	731
DimLocation	12
DimProperty	250
FactExpense	750
FactListing	600
FactSale	360
FactTransactionCost	0
## :speech_balloon: SSMS
The schema is ready. `FactTransactionCost` exists but contains **0 rows**, so the profitability query currently includes only property-level expenses.

### Current status

| Table | Rows |
|---|---:|
| `DimAgent` | 20 |
| `DimDate` | 731 |
| `DimLocation` | 12 |
| `DimProperty` | 250 |
| `FactExpense` | 750 |
| `FactListing` | 600 |
| `FactSale` | 360 |
| `FactTransactionCost` | 0 |

The next step is to populate `FactTransactionCost` with synthetic sale-level costs such as:

- Commission: 5.5% of sale price
- Closing costs: 1.5%
- Financing costs: 2.0%
- Transfer tax: 0.5%

After population, the profitability query will calculate a more realistic estimated net profit.

**Confirm that I should generate and insert these synthetic transaction-cost rows into `dbo.FactTransactionCost`.**

___

## :bust_in_silhouette:
proceed
## :speech_balloon: SSMS

1. Ran mssql_execute_query :white_check_mark:
1. Ran mssql_connect_server :white_check_mark:
1. Ran mssql_execute_query :white_check_mark:
Transaction costs were populated successfully.

### Result

- **Transaction-cost rows:** 1,440
- **Sales covered:** 360
- **Cost categories per sale:** 4
- **Total transaction costs:** `$17,301,346.91`

The four generated categories are:

- Commission: 5.5%
- Closing: 1.5%
- Financing: 2.0%
- Transfer tax: 0.5%

## Important accounting distinction

Your profitability query currently includes both seller-paid and buyer-paid costs. For seller profitability, exclude financing costs marked as paid by the buyer.

Use this corrected query:
```sql
USE RealEstateAnalytics;

WITH SaleCosts AS
(
    SELECT
        SaleID,
        SUM(Amount) AS SellerTransactionCosts
    FROM dbo.FactTransactionCost
    WHERE PaidBy = 'Seller'
    GROUP BY SaleID
),
PropertyCosts AS
(
    SELECT
        PropertyID,
        SUM(Amount) AS PropertyCosts
    FROM dbo.FactExpense
    GROUP BY PropertyID
)
SELECT
    s.SaleID,
    p.PropertyType,
    s.SalePrice,
    COALESCE(sc.SellerTransactionCosts, 0) AS SellerTransactionCosts,
    COALESCE(pc.PropertyCosts, 0) AS PropertyCosts,
    s.SalePrice
        - COALESCE(sc.SellerTransactionCosts, 0)
        - COALESCE(pc.PropertyCosts, 0) AS EstimatedSellerNetProfit
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
INNER JOIN dbo.DimProperty AS p
    ON p.PropertyID = l.PropertyID
LEFT JOIN SaleCosts AS sc
    ON sc.SaleID = s.SaleID
LEFT JOIN PropertyCosts AS pc
    ON pc.PropertyID = p.PropertyID;
```

This produces a more accurate seller-side profitability measure. Keep buyer financing costs available for a separate buyer economics analysis.

___

## :bust_in_silhouette:
1	Single Family	187660.15	14074.51	2825.00	170760.64
2	Townhouse	206471.04	15485.34	2900.00	188085.70
3	Condo	265008.15	19875.61	3125.00	242007.54
4	Single Family	285222.00	21391.65	3200.00	260630.35
5	Townhouse	305786.59	22933.99	3275.00	279577.60
6	Condo	369584.80	27718.85	3500.00	338365.95
7	Single Family	391552.35	29366.43	3575.00	358610.92
8	Townhouse	367017.36	27526.30	3650.00	335841.06
9	Condo	429763.35	32232.25	3875.00	393656.10
10	Single Family	451380.16	33853.51	3950.00	413576.65
11	Townhouse	473347.71	35501.08	2750.00	435096.63
12	Condo	541354.80	40601.60	2975.00	497778.20
13	Single Family	564725.31	42354.40	3050.00	519320.91
14	Townhouse	588446.56	44133.49	3125.00	541188.07
15	Condo	587503.75	44062.79	3350.00	540090.96
16	Single Family	610523.52	45789.26	3425.00	561309.26
17	Townhouse	633894.03	47542.05	3500.00	582851.98
18	Condo	706110.00	52958.25	3725.00	649426.75
19	Single Family	730883.47	54816.26	3800.00	672267.21
20	Townhouse	756007.68	56700.58	3875.00	695432.10
21	Condo	833484.75	62511.35	2825.00	768148.40
22	Single Family	762652.08	57198.90	2900.00	702553.18
23	Townhouse	787425.55	59056.92	2975.00	725393.63
24	Condo	177850.40	13338.78	3200.00	161311.62
25	Single Family	197026.83	14777.01	3275.00	178974.82
26	Townhouse	216554.00	16241.55	3350.00	196962.45
27	Condo	277239.95	20793.00	3575.00	252871.95
28	Single Family	298170.08	22362.75	3650.00	272157.33
29	Townhouse	319450.95	23958.81	3725.00	291767.14
30	Condo	342576.00	25693.20	3950.00	312932.80
31	Single Family	363155.39	27236.66	2750.00	333168.73
32	Townhouse	384085.52	28806.41	2825.00	352454.11
33	Condo	448980.35	33673.53	3050.00	412256.82
34	Single Family	471313.44	35348.51	3125.00	432839.93
35	Townhouse	493997.27	37049.80	3200.00	453747.47
36	Condo	500286.80	37521.50	3425.00	459340.30
37	Single Family	522269.15	39170.19	3500.00	479598.96
38	Townhouse	544602.24	40845.16	3575.00	500182.08
39	Condo	613705.95	46027.95	3800.00	563878.00
40	Single Family	637442.00	47808.15	3875.00	585758.85
41	Townhouse	661528.79	49614.65	3950.00	607964.14
42	Condo	735893.60	55192.02	2900.00	677801.58
43	Single Family	761383.35	57103.75	2975.00	701304.60
44	Townhouse	698104.16	52357.81	3050.00	642696.35
45	Condo	771416.75	57856.25	3275.00	710285.50
46	Single Family	796555.76	59741.69	3350.00	733464.07
47	Townhouse	822045.51	61653.41	3425.00	756967.10
48	Condo	186619.20	13996.45	3650.00	168972.75
49	Single Family	206511.91	15488.40	3725.00	187298.51
50	Townhouse	226755.36	17006.65	3800.00	205948.71
51	Condo	257112.75	19283.45	2750.00	235079.30
52	Single Family	276654.72	20749.10	2825.00	253080.62
53	Townhouse	296547.43	22241.06	2900.00	271406.37
54	Condo	358330.00	26874.75	3125.00	328330.25
55	Single Family	379625.67	28471.93	3200.00	347953.74
56	Townhouse	401272.08	30095.40	3275.00	367901.68
57	Condo	468315.75	35123.69	3500.00	429692.06
58	Single Family	435738.88	32680.41	3575.00	399483.47
59	Townhouse	457034.55	34277.59	3650.00	419106.96
60	Condo	523026.00	39226.95	3875.00	479924.05
61	Single Family	545724.63	40929.34	3950.00	500845.29
62	Townhouse	568774.00	42658.05	2750.00	523365.95
63	Condo	640026.55	48001.99	2975.00	589049.56
64	Single Family	664478.88	49835.91	3050.00	611592.97
65	Townhouse	689281.95	51696.15	3125.00	634460.80
66	Condo	680707.20	51053.05	3350.00	626304.15
67	Single Family	704808.79	52860.65	3425.00	648523.14
68	Townhouse	729261.12	54694.59	3500.00	671066.53
69	Condo	804722.55	60354.19	3725.00	740643.36
70	Single Family	830577.84	62293.34	3800.00	764484.50
71	Townhouse	856783.87	64258.79	3875.00	788650.08
72	Condo	173373.60	13003.02	2825.00	157545.58
73	Single Family	191878.15	14390.86	2900.00	174587.29
74	Townhouse	210733.44	15805.01	2975.00	191953.43
75	Condo	269403.75	20205.29	3200.00	245998.46
76	Single Family	289662.00	21724.65	3275.00	264662.35
77	Townhouse	310270.99	23270.31	3350.00	283650.68
78	Condo	374202.40	28065.18	3575.00	342562.22
79	Single Family	396214.35	29716.08	3650.00	362848.27
80	Townhouse	371190.96	27839.31	3725.00	339626.65
81	Condo	434070.15	32555.26	3950.00	397564.89
82	Single Family	455731.36	34179.85	2750.00	418801.51
83	Townhouse	477743.31	35830.75	2825.00	439087.56
84	Condo	545883.60	40941.27	3050.00	501892.33
85	Single Family	569298.51	42697.39	3125.00	523476.12
86	Townhouse	593064.16	44479.81	3200.00	545384.35
87	Condo	591721.75	44379.14	3425.00	543917.61
88	Single Family	614785.92	46108.95	3500.00	565176.97
89	Townhouse	638200.83	47865.06	3575.00	586760.77
90	Condo	710550.00	53291.25	3800.00	653458.75
91	Single Family	735367.87	55152.59	3875.00	676340.28
92	Townhouse	760536.48	57040.24	3950.00	699546.24
93	Condo	838146.75	62861.00	2900.00	772385.75
94	Single Family	766825.68	57511.93	2975.00	706338.75
95	Townhouse	791643.55	59373.27	3050.00	729220.28
96	Condo	182201.60	13665.12	3275.00	165261.48
97	Single Family	201422.43	15106.68	3350.00	182965.75
98	Townhouse	220994.00	16574.55	3425.00	200994.45
99	Condo	281813.15	21135.99	3650.00	257027.16
100	Single Family	302787.68	22709.08	3725.00	276353.60
101	Townhouse	324112.95	24308.46	3800.00	296004.49
102	Condo	346838.40	26012.88	2750.00	318075.52
103	Single Family	367462.19	27559.66	2825.00	337077.53
104	Townhouse	388436.72	29132.75	2900.00	356403.97
105	Condo	453464.75	34009.85	3125.00	416329.90
106	Single Family	475842.24	35688.16	3200.00	436954.08
107	Townhouse	498570.47	37392.79	3275.00	457902.68
108	Condo	504460.40	37834.53	3500.00	463125.87
109	Single Family	526487.15	39486.54	3575.00	483425.61
110	Townhouse	548864.64	41164.85	3650.00	504049.79
111	Condo	618101.55	46357.62	3875.00	567868.93
112	Single Family	641882.00	48141.15	3950.00	589790.85
113	Townhouse	666013.19	49951.00	2750.00	613312.19
114	Condo	740511.20	55538.35	2975.00	681997.85
115	Single Family	766045.35	57453.40	3050.00	705541.95
116	Townhouse	702277.76	52670.84	3125.00	646481.92
117	Condo	775723.55	58179.27	3350.00	714194.28
118	Single Family	800906.96	60068.01	3425.00	737413.95
119	Townhouse	826441.11	61983.09	3500.00	760958.02
120	Condo	191148.00	14336.10	3725.00	173086.90
121	Single Family	211085.11	15831.39	3800.00	191453.72
122	Townhouse	231372.96	17352.96	3875.00	210145.00
123	Condo	261330.75	19599.80	2825.00	238905.95
124	Single Family	280917.12	21068.79	2900.00	256948.33
125	Townhouse	300854.23	22564.06	2975.00	275315.17
126	Condo	362770.00	27207.75	3200.00	332362.25
127	Single Family	384110.07	28808.25	3275.00	352026.82
128	Townhouse	405800.88	30435.06	3350.00	372015.82
129	Condo	472977.75	35473.34	3575.00	433929.41
130	Single Family	439912.48	32993.44	3650.00	403269.04
131	Townhouse	461252.55	34593.94	3725.00	422933.61
132	Condo	527377.20	39553.30	3950.00	483873.90
133	Single Family	550120.23	41259.01	2750.00	506111.22
134	Townhouse	573214.00	42991.05	2825.00	527397.95
135	Condo	644599.75	48344.99	3050.00	593204.76
136	Single Family	669096.48	50182.24	3125.00	615789.24
137	Townhouse	693943.95	52045.80	3200.00	638698.15
138	Condo	684969.60	51372.72	3425.00	630171.88
139	Single Family	709115.59	53183.67	3500.00	652431.92
140	Townhouse	733612.32	55020.92	3575.00	675016.40
141	Condo	809206.95	60690.51	3800.00	744716.44
142	Single Family	835106.64	62633.00	3875.00	768598.64
143	Townhouse	861357.07	64601.79	3950.00	792805.28
144	Condo	177547.20	13316.05	2900.00	161331.15
145	Single Family	196096.15	14707.21	2975.00	178413.94
146	Townhouse	214995.84	16124.69	3050.00	195821.15
147	Condo	273799.35	20534.95	3275.00	249989.40
148	Single Family	294102.00	22057.65	3350.00	268694.35
149	Townhouse	314755.39	23606.66	3425.00	287723.73
150	Condo	378820.00	28411.50	3650.00	346758.50
151	Single Family	400876.35	30065.73	2825.00	367985.62
152	Townhouse	375364.56	28152.34	2900.00	344312.22
153	Condo	438376.95	32878.26	3125.00	402373.69
154	Single Family	460082.56	34506.19	3200.00	422376.37
155	Townhouse	482138.91	36160.41	3275.00	442703.50
156	Condo	550412.40	41280.93	3500.00	505631.47
157	Single Family	573871.71	43040.38	3575.00	527256.33
158	Townhouse	597681.76	44826.14	3650.00	549205.62
159	Condo	595939.75	44695.49	3875.00	547369.26
160	Single Family	619048.32	46428.62	3950.00	568669.70
161	Townhouse	642507.63	48188.07	2750.00	591569.56
162	Condo	714990.00	53624.25	2975.00	658390.75
163	Single Family	729752.27	54731.41	3050.00	671970.86
164	Townhouse	754865.28	56614.90	3125.00	695125.38
165	Condo	832308.75	62423.15	3350.00	766535.60
166	Single Family	761599.28	57119.95	3425.00	701054.33
167	Townhouse	786361.55	58977.12	3500.00	723884.43
168	Condo	176752.80	13256.45	3725.00	159771.35
169	Single Family	195918.03	14693.85	3800.00	177424.18
170	Townhouse	215434.00	16157.55	3875.00	195401.45
171	Condo	276086.35	20706.48	2825.00	252554.87
172	Single Family	297005.28	22275.40	2900.00	271829.88
173	Townhouse	318274.95	23870.61	2975.00	291429.34
174	Condo	341500.80	25612.55	3200.00	312688.25
175	Single Family	362068.99	27155.16	3275.00	331638.83
176	Townhouse	382987.92	28724.10	3350.00	350913.82
177	Condo	447849.15	33588.69	3575.00	410685.46
178	Single Family	470171.04	35262.84	3650.00	431258.20
179	Townhouse	492843.67	36963.28	3725.00	452155.39
180	Condo	499234.00	37442.55	3950.00	457841.45
181	Single Family	521205.15	39090.39	2750.00	479364.76
182	Townhouse	543527.04	40764.54	2825.00	499937.50
183	Condo	612597.15	45944.79	3050.00	563602.36
184	Single Family	636322.00	47724.15	3125.00	585472.85
185	Townhouse	660397.59	49529.82	3200.00	607667.77
186	Condo	734728.80	55104.65	3425.00	676199.15
187	Single Family	760207.35	57015.55	3500.00	699691.80
188	Townhouse	697051.36	52278.85	3575.00	641197.51
189	Condo	770330.35	57774.78	3800.00	708755.57
190	Single Family	795458.16	59659.36	3875.00	731923.80
191	Townhouse	820936.71	61570.25	3950.00	755416.46
192	Condo	185476.80	13910.75	2900.00	168666.05
193	Single Family	205358.31	15401.87	2975.00	186981.44
194	Townhouse	225590.56	16919.29	3050.00	205621.27
195	Condo	256048.75	19203.65	3275.00	233570.10
196	Single Family	275579.52	20668.46	3350.00	251561.06
197	Townhouse	295461.03	22159.59	3425.00	269876.44
198	Condo	357210.00	26790.75	3650.00	326769.25
199	Single Family	378494.47	28387.09	3725.00	346382.38
200	Townhouse	400129.68	30009.73	3800.00	366319.95
201	Condo	467139.75	35035.49	2750.00	429354.26
202	Single Family	434686.08	32601.45	2825.00	399259.63
203	Townhouse	455970.55	34197.79	2900.00	418872.76
204	Condo	521928.40	39144.63	3125.00	479658.77
205	Single Family	544615.83	40846.19	3200.00	500569.64
206	Townhouse	567654.00	42574.05	3275.00	521804.95
207	Condo	638872.95	47915.46	3500.00	587457.49
208	Single Family	663314.08	49748.55	3575.00	609990.53
209	Townhouse	688105.95	51607.95	3650.00	632848.00
210	Condo	679632.00	50972.40	3875.00	624784.60
211	Single Family	703722.39	52779.18	3950.00	646993.21
212	Townhouse	728163.52	54612.26	2750.00	670801.26
213	Condo	803591.35	60269.35	2975.00	740347.00
214	Single Family	829435.44	62207.66	3050.00	764177.78
215	Townhouse	855630.27	64172.26	3125.00	788333.01
216	Condo	172320.80	12924.05	3350.00	156046.75
217	Single Family	190814.15	14311.06	3425.00	173078.09
218	Townhouse	209658.24	15724.36	3500.00	190433.88
219	Condo	268294.95	20122.11	3725.00	244447.84
220	Single Family	288542.00	21640.65	3800.00	263101.35
221	Townhouse	309139.79	23185.49	3875.00	282079.30
222	Condo	373037.60	27977.82	2825.00	342234.78
223	Single Family	395038.35	29627.88	2900.00	362510.47
224	Townhouse	370138.16	27760.36	2975.00	339402.80
225	Condo	432983.75	32473.79	3200.00	397309.96
226	Single Family	454633.76	34097.54	3275.00	417261.22
227	Townhouse	476634.51	35747.59	3350.00	437536.92
228	Condo	544741.20	40855.60	3575.00	500310.60
229	Single Family	568144.91	42610.86	3650.00	521884.05
230	Townhouse	591899.36	44392.45	3725.00	543781.91
231	Condo	590657.75	44299.34	3950.00	542408.41
232	Single Family	613710.72	46028.30	2750.00	564932.42
233	Townhouse	637114.43	47783.58	2825.00	586505.85
234	Condo	709430.00	53207.25	3050.00	653172.75
235	Single Family	734236.67	55067.75	3125.00	676043.92
236	Townhouse	759394.08	56954.55	3200.00	699239.53
237	Condo	836970.75	62772.80	3425.00	770772.95
238	Single Family	765772.88	57432.96	3500.00	704839.92
239	Townhouse	790579.55	59293.47	3575.00	727711.08
240	Condo	181104.00	13582.80	3800.00	163721.20
241	Single Family	200313.63	15023.52	3875.00	181415.11
242	Townhouse	219874.00	16490.55	3950.00	199433.45
243	Condo	280659.55	21049.47	2900.00	256710.08
244	Single Family	301622.88	22621.71	2975.00	276026.17
245	Townhouse	322936.95	24220.26	3050.00	295666.69
246	Condo	345763.20	25932.25	3275.00	316555.95
247	Single Family	366375.79	27478.19	3350.00	335547.60
248	Townhouse	387339.12	29050.44	3425.00	354863.68
249	Condo	452333.55	33925.02	3650.00	414758.53
250	Single Family	474699.84	35602.49	3725.00	435372.35
251	Townhouse	497416.87	37306.26	3800.00	456310.61
252	Condo	503407.60	37755.57	2750.00	462902.03
253	Single Family	525423.15	39406.74	2825.00	483191.41
254	Townhouse	547789.44	41084.21	2900.00	503805.23
255	Condo	616992.75	46274.45	3125.00	567593.30
256	Single Family	640762.00	48057.15	3200.00	589504.85
257	Townhouse	664881.99	49866.15	3275.00	611740.84
258	Condo	739346.40	55450.98	3500.00	680395.42
259	Single Family	764869.35	57365.20	3575.00	703929.15
260	Townhouse	701224.96	52591.86	3650.00	644983.10
261	Condo	774637.15	58097.79	3875.00	712664.36
262	Single Family	799809.36	59985.70	3950.00	735873.66
263	Townhouse	825332.31	61899.92	2750.00	760682.39
264	Condo	190005.60	14250.42	2975.00	172780.18
265	Single Family	209931.51	15744.86	3050.00	191136.65
266	Townhouse	230208.16	17265.61	3125.00	209817.55
267	Condo	260266.75	19520.00	3350.00	237396.75
268	Single Family	279841.92	20988.15	3425.00	255428.77
269	Townhouse	299767.83	22482.59	3500.00	273785.24
270	Condo	361650.00	27123.75	3725.00	330801.25
271	Single Family	382978.87	28723.41	3800.00	350455.46
272	Townhouse	404658.48	30349.39	3875.00	370434.09
273	Condo	471801.75	35385.14	2825.00	433591.61
274	Single Family	438859.68	32914.48	2900.00	403045.20
275	Townhouse	460188.55	34514.14	2975.00	422699.41
276	Condo	526279.60	39470.97	3200.00	483608.63
277	Single Family	549011.43	41175.86	3275.00	504560.57
278	Townhouse	572094.00	42907.05	3350.00	525836.95
279	Condo	643446.15	48258.46	3575.00	591612.69
280	Single Family	667931.68	50094.88	3650.00	614186.80
281	Townhouse	692767.95	51957.60	3725.00	637085.35
282	Condo	683894.40	51292.08	3950.00	628652.32
283	Single Family	708029.19	53102.20	2750.00	652176.99
284	Townhouse	732514.72	54938.60	2825.00	674751.12
285	Condo	808075.75	60605.69	3050.00	744420.06
286	Single Family	833964.24	62547.31	3125.00	768291.93
287	Townhouse	860203.47	64515.26	3200.00	792488.21
288	Condo	176494.40	13237.08	3425.00	159832.32
289	Single Family	195032.15	14627.41	3500.00	176904.74
290	Townhouse	213920.64	16044.05	3575.00	194301.59
291	Condo	272690.55	20451.79	3800.00	248438.76
292	Single Family	292982.00	21973.65	3875.00	267133.35
293	Townhouse	313624.19	23521.81	3950.00	286152.38
294	Condo	377655.20	28324.15	2900.00	346431.05
295	Single Family	399700.35	29977.53	2975.00	366747.82
296	Townhouse	374311.76	28073.39	3050.00	343188.37
297	Condo	437290.55	32796.79	3275.00	401218.76
298	Single Family	458984.96	34423.86	3350.00	421211.10
299	Townhouse	481030.11	36077.26	3425.00	441527.85
300	Condo	549270.00	41195.25	3650.00	504424.75
301	Single Family	572718.11	42953.86	2825.00	526939.25
302	Townhouse	596516.96	44738.76	2900.00	548878.20
303	Condo	594875.75	44615.69	3125.00	547135.06
304	Single Family	617973.12	46347.99	3200.00	568425.13
305	Townhouse	641421.23	48106.60	3275.00	590039.63
306	Condo	713870.00	53540.25	3500.00	656829.75
307	Single Family	738721.07	55404.09	3575.00	679741.98
308	Townhouse	763922.88	57294.21	3650.00	702978.67
309	Condo	841632.75	63122.45	3875.00	774635.30
310	Single Family	769946.48	57745.99	3950.00	708250.49
311	Townhouse	794797.55	59609.82	2750.00	732437.73
312	Condo	185455.20	13909.15	2975.00	168571.05
313	Single Family	204709.23	15353.20	3050.00	186306.03
314	Townhouse	224314.00	16823.55	3125.00	204365.45
315	Condo	285232.75	21392.45	3350.00	260490.30
316	Single Family	306240.48	22968.04	3425.00	279847.44
317	Townhouse	327598.95	24569.91	3500.00	299529.04
318	Condo	350025.60	26251.92	3725.00	320048.68
319	Single Family	370682.59	27801.19	3800.00	339081.40
320	Townhouse	391690.32	29376.77	3875.00	358438.55
321	Condo	456817.95	34261.35	2825.00	419731.60
322	Single Family	479228.64	35942.15	2900.00	440386.49
323	Townhouse	501990.07	37649.25	2975.00	461365.82
324	Condo	507581.20	38068.60	3200.00	466312.60
325	Single Family	520141.15	39010.59	3275.00	477855.56
326	Townhouse	542451.84	40683.89	3350.00	498417.95
327	Condo	611488.35	45861.63	3575.00	562051.72
328	Single Family	635202.00	47640.15	3650.00	583911.85
329	Townhouse	659266.39	49444.98	3725.00	606096.41
330	Condo	733564.00	55017.30	3950.00	674596.70
331	Single Family	759031.35	56927.35	2750.00	699354.00
332	Townhouse	695998.56	52199.89	2825.00	640973.67
333	Condo	769243.95	57693.30	3050.00	708500.65
334	Single Family	794360.56	59577.04	3125.00	731658.52
335	Townhouse	819827.91	61487.10	3200.00	755140.81
336	Condo	184334.40	13825.08	3425.00	167084.32
337	Single Family	204204.71	15315.35	3500.00	185389.36
338	Townhouse	224425.76	16831.94	3575.00	204018.82
339	Condo	254984.75	19123.85	3800.00	232060.90
340	Single Family	274504.32	20587.82	3875.00	250041.50
341	Townhouse	294374.63	22078.09	3950.00	268346.54
342	Condo	356090.00	26706.75	2900.00	326483.25
343	Single Family	377363.27	28302.25	2975.00	346086.02
344	Townhouse	398987.28	29924.05	3050.00	366013.23
345	Condo	465963.75	34947.29	3275.00	427741.46
346	Single Family	433633.28	32522.50	3350.00	397760.78
347	Townhouse	454906.55	34117.99	3425.00	417363.56
348	Condo	520830.80	39062.30	3650.00	478118.50
349	Single Family	543507.03	40763.04	3725.00	499018.99
350	Townhouse	566534.00	42490.05	3800.00	520243.95
351	Condo	637719.35	47828.95	2750.00	587140.40
352	Single Family	662149.28	49661.20	2825.00	609663.08
353	Townhouse	686929.95	51519.75	2900.00	632510.20
354	Condo	678556.80	50891.75	3125.00	624540.05
355	Single Family	702635.99	52697.70	3200.00	646738.29
356	Townhouse	727065.92	54529.95	3275.00	669260.97
357	Condo	802460.15	60184.51	3500.00	738775.64
358	Single Family	828293.04	62121.99	3575.00	762596.05
359	Townhouse	854476.67	64085.75	3650.00	786740.92
360	Condo	171268.00	12845.10	3875.00	154547.90
## :speech_balloon: SSMS
The query returned **360 sale-level profitability rows** successfully.

### What the results show

- Seller transaction costs are approximately **7.5% of sale price**:
  - Commission: 5.5%
  - Closing: 1.5%
  - Transfer tax: 0.5%
- Property costs range from approximately **$2,750 to $3,950**.
- Estimated seller net profit ranges from approximately:
  - **Lowest:** `$154,547.90`
  - **Highest:** `$792,805.28`
- The repeated property-type pattern and regular cost values confirm that the dataset is synthetic.

### Important issue

This query subtracts the **full property expense total from every sale** associated with that property:
```sql
COALESCE(pc.PropertyCosts, 0)
```

If a property has multiple sales, its expenses are counted repeatedly. Allocate property expenses across the property's sales before calculating profit.

## Corrected property-type profitability query
```sql
USE RealEstateAnalytics;

WITH SellerSaleCosts AS
(
    SELECT
        SaleID,
        SUM(Amount) AS SellerTransactionCosts
    FROM dbo.FactTransactionCost
    WHERE PaidBy = 'Seller'
    GROUP BY SaleID
),
PropertyCosts AS
(
    SELECT
        PropertyID,
        SUM(Amount) AS TotalPropertyCosts
    FROM dbo.FactExpense
    GROUP BY PropertyID
),
PropertySales AS
(
    SELECT
        l.PropertyID,
        COUNT_BIG(*) AS PropertySaleCount
    FROM dbo.FactSale AS s
    INNER JOIN dbo.FactListing AS l
        ON l.ListingID = s.ListingID
    GROUP BY
        l.PropertyID
),
SaleProfit AS
(
    SELECT
        p.PropertyType,
        s.SalePrice,
        COALESCE(ssc.SellerTransactionCosts, 0) AS SellerTransactionCosts,
        COALESCE(
            pc.TotalPropertyCosts / NULLIF(ps.PropertySaleCount, 0),
            0
        ) AS AllocatedPropertyCosts
    FROM dbo.FactSale AS s
    INNER JOIN dbo.FactListing AS l
        ON l.ListingID = s.ListingID
    INNER JOIN dbo.DimProperty AS p
        ON p.PropertyID = l.PropertyID
    LEFT JOIN SellerSaleCosts AS ssc
        ON ssc.SaleID = s.SaleID
    LEFT JOIN PropertyCosts AS pc
        ON pc.PropertyID = p.PropertyID
    LEFT JOIN PropertySales AS ps
        ON ps.PropertyID = p.PropertyID
)
SELECT
    PropertyType,
    COUNT_BIG(*) AS SaleCount,
    CAST(SUM(SalePrice) AS decimal(16, 2)) AS TotalSalesRevenue,
    CAST(SUM(SellerTransactionCosts) AS decimal(16, 2))
        AS TotalSellerTransactionCosts,
    CAST(SUM(AllocatedPropertyCosts) AS decimal(16, 2))
        AS TotalAllocatedPropertyCosts,
    CAST(
        SUM(
            SalePrice
            - SellerTransactionCosts
            - AllocatedPropertyCosts
        ) AS decimal(16, 2)
    ) AS EstimatedSellerNetProfit,
    CAST(
        AVG(
            SalePrice
            - SellerTransactionCosts
            - AllocatedPropertyCosts
        ) AS decimal(14, 2)
    ) AS AverageSellerNetProfit,
    CAST(
        SUM(
            SalePrice
            - SellerTransactionCosts
            - AllocatedPropertyCosts
        )
        / NULLIF(SUM(SalePrice), 0) * 100
        AS decimal(6, 2)
    ) AS EstimatedNetMarginPercent
FROM SaleProfit
GROUP BY
    PropertyType
ORDER BY
    EstimatedSellerNetProfit DESC;
```

Use this aggregated result for the **profitability dashboard visual**.

___

## :bust_in_silhouette:
Townhouse	120	62705948.60	4702946.10	167050.00	57835952.30	481966.27	92.23
Single Family	120	60664353.80	4549826.56	167125.00	55947402.04	466228.35	92.22
Condo	120	58749137.00	4406185.31	168100.00	54174851.49	451457.10	92.21
## :speech_balloon: SSMS
## Corrected profitability results

| Property Type | Revenue | Seller Costs | Property Costs | Estimated Net Profit | Margin |
|---|---:|---:|---:|---:|---:|
| Townhouse | $62.71M | $4.70M | $167,050 | **$57.84M** | **92.23%** |
| Single Family | $60.66M | $4.55M | $167,125 | $55.95M | 92.22% |
| Condo | $58.75M | $4.41M | $168,100 | $54.17M | 92.21% |

### Overall interpretation

- **Townhouses** generate the highest revenue and estimated seller net profit.
- **Condos** generate the lowest total profit.
- Seller transaction costs account for approximately **7.5% of sales revenue**.
- Property-level costs are small compared with transaction costs.
- The combined estimated seller net profit is approximately **$167.96 million**.
- The overall estimated net margin is approximately **92.22%**.

The margin is still high because the synthetic model includes only limited operating expenses. A real model would also include acquisition cost, mortgage interest, major repairs, vacancy, insurance, management fees, and depreciation.

## Dashboard recommendation

Use this query as the source for a **Profitability by Property Type** visual:

- **Axis:** `PropertyType`
- **Values:** `EstimatedSellerNetProfit`
- **Tooltip:** `EstimatedNetMarginPercent`, `TotalSellerTransactionCosts`, `TotalAllocatedPropertyCosts`
- **Chart:** Clustered bar chart

Your core SQL analysis is now complete. The remaining work is dashboard implementation and documenting the synthetic cost assumptions.

___

## :bust_in_silhouette:
generate a comprehensive report of what has been achieved from the beginning of prompt to the last including all sql provided
## :speech_balloon: SSMS
# Real Estate Analytics Project Report

## 1. Project objective

A synthetic real-estate analytics database was created and analyzed in SQL Server. The work covered:

1. SQL Server installation verification
2. Database creation
3. Data modeling
4. Synthetic dataset generation
5. Data-quality validation
6. Descriptive analysis
7. Market trend analysis
8. Agent performance analysis
9. Property-type analysis
10. Expense and profitability modeling
11. Executive KPI creation
12. Dashboard preparation

---

# 2. SQL Server environment

The work was performed on:
```plaintext
Server: SOLUTION
Database: RealEstateAnalytics
Engine: SQL Server 2025
Edition: Standard Developer Edition
Compatibility level: 170
```

The database was created successfully using:
```sql
CREATE DATABASE [RealEstateAnalytics];
```

---

# 3. Initial SQL Server verification

The first validation query confirmed that the SQL Server system databases were available:
```sql
SELECT
    name,
    state_desc,
    recovery_model_desc
FROM sys.databases
ORDER BY name;
```

This verified that the SQL Server installation was operational and that the database engine was accessible from SSMS.

---

# 4. Database design

The database was designed using a dimensional model with dimension and fact tables.

## Dimension tables

| Table | Purpose |
|---|---|
| `DimDate` | Calendar, month, quarter, year, weekend, and season analysis |
| `DimLocation` | City, ZIP code, neighborhood, income, latitude, longitude |
| `DimAgent` | Agent, agency, hire date, and specialty |
| `DimProperty` | Property characteristics and location |

## Fact tables

| Table | Purpose |
|---|---|
| `FactListing` | Listing date, price, status, source, and days on market |
| `FactSale` | Contract, close date, sale price, financing, buyer type, and commission |
| `FactExpense` | Property-level taxes, insurance, and maintenance |
| `FactTransactionCost` | Sale-level commission, closing, financing, and transfer costs |

The generated database included primary keys, foreign keys, check constraints, and indexes.

---

# 5. Generated dataset

The synthetic dataset contains:

| Table | Rows |
|---|---:|
| `DimDate` | 731 |
| `DimLocation` | 12 |
| `DimAgent` | 20 |
| `DimProperty` | 250 |
| `FactListing` | 600 |
| `FactSale` | 360 |
| `FactExpense` | 750 |
| `FactTransactionCost` | 1,440 |

The four transaction-cost records per sale produced:
```plaintext
360 sales × 4 cost categories = 1,440 transaction-cost rows
```

The transaction-cost assumptions were:

| Category | Rate |
|---|---:|
| Commission | 5.5% |
| Closing costs | 1.5% |
| Financing costs | 2.0% |
| Transfer tax | 0.5% |

Total generated transaction costs:
```plaintext
$17,301,346.91
```

---

# 6. Table inventory query

The database structure was verified using:
```sql
USE RealEstateAnalytics;

SELECT
    t.name AS TableName,
    SUM(p.rows) AS RowsInTable
FROM sys.tables AS t
INNER JOIN sys.partitions AS p
    ON p.object_id = t.object_id
   AND p.index_id IN (0, 1)
WHERE t.name IN
(
    'DimDate',
    'DimLocation',
    'DimAgent',
    'DimProperty',
    'FactListing',
    'FactSale',
    'FactExpense',
    'FactTransactionCost'
)
GROUP BY
    t.name
ORDER BY
    t.name;
```

The alias `RowsInTable` was used after the original alias `RowCount` caused:
```plaintext
Msg 156, Level 15
Incorrect syntax near the keyword 'RowCount'.
```

---

# 7. Neighborhood analysis

The following query compared neighborhood-level sales:
```sql
USE RealEstateAnalytics;

SELECT
    loc.City,
    loc.Neighborhood,
    COUNT_BIG(s.SaleID) AS SaleCount,
    CAST(AVG(s.SalePrice) AS decimal(14, 2)) AS AverageSalePrice,
    CAST(AVG(CAST(l.DaysOnMarket AS decimal(10, 2)))
        AS decimal(10, 2)) AS AverageDaysOnMarket,
    CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet, 0))
        AS decimal(12, 2)) AS AverageSalePricePerSqFt,
    CAST(AVG(s.SalePrice / NULLIF(l.ListPrice, 0) * 100)
        AS decimal(6, 2)) AS AverageSaleToListPercent
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
INNER JOIN dbo.DimProperty AS p
    ON p.PropertyID = l.PropertyID
INNER JOIN dbo.DimLocation AS loc
    ON loc.LocationID = p.LocationID
GROUP BY
    loc.City,
    loc.Neighborhood
ORDER BY
    AverageSalePrice DESC;
```

## Key results

- Highest average sale price: **Buda — Garlic Creek**
- Lowest average sale price: **Austin — Zilker**
- Fastest average selling time: **Austin — Zilker**
- Slowest average selling time: **Buda — Garlic Creek**
- Highest price per square foot: **Kyle — Plum Creek**
- Highest sale-to-list percentage: **Austin — Downtown**

---

# 8. Monthly market trend analysis

The following query analyzed sales by closing month:
```sql
USE RealEstateAnalytics;

SELECT
    DATEFROMPARTS(YEAR(s.CloseDate), MONTH(s.CloseDate), 1)
        AS SaleMonth,
    COUNT_BIG(*) AS SaleCount,
    CAST(AVG(s.SalePrice) AS decimal(14, 2))
        AS AverageSalePrice,
    CAST(AVG(CAST(l.DaysOnMarket AS decimal(10, 2)))
        AS decimal(10, 2)) AS AverageDaysOnMarket,
    CAST(AVG(s.SalePrice / NULLIF(l.ListPrice, 0) * 100)
        AS decimal(6, 2)) AS AverageSaleToListPercent
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
GROUP BY
    DATEFROMPARTS(YEAR(s.CloseDate), MONTH(s.CloseDate), 1)
ORDER BY
    SaleMonth;
```

## Key results

- Highest average sale price: **June 2023 — $675,155.52**
- Lowest average sale price: **February 2024 — $469,821.48**
- Highest average DOM: **June 2023 — 107.90 days**
- Lowest average DOM: **February 2024 — 29 days**
- Sale-to-list performance remained between approximately **99% and 100%**

Several months had no sales in the synthetic data. This should not automatically be interpreted as zero market activity in a production system. A calendar table should be used to display missing months explicitly.

---

# 9. Agent performance analysis
```sql
USE RealEstateAnalytics;

SELECT
    a.AgentName,
    a.AgencyName,
    COUNT_BIG(s.SaleID) AS SaleCount,
    CAST(SUM(s.SalePrice) AS decimal(16, 2))
        AS TotalSalesRevenue,
    CAST(AVG(s.SalePrice) AS decimal(14, 2))
        AS AverageSalePrice,
    CAST(AVG(CAST(l.DaysOnMarket AS decimal(10, 2)))
        AS decimal(10, 2)) AS AverageDaysOnMarket,
    CAST(AVG(s.SalePrice / NULLIF(l.ListPrice, 0) * 100)
        AS decimal(6, 2)) AS AverageSaleToListPercent
FROM dbo.DimAgent AS a
INNER JOIN dbo.FactListing AS l
    ON l.AgentID = a.AgentID
INNER JOIN dbo.FactSale AS s
    ON s.ListingID = l.ListingID
GROUP BY
    a.AgentName,
    a.AgencyName
ORDER BY
    TotalSalesRevenue DESC;
```

## Key results

- Highest total revenue: **Agent 17 — $19.52 million**
- Highest average sale price: **Agent 17 — $650,630**
- Best sale-to-list percentage: **Agents 15, 11, and 7 — 101%**
- Fastest average selling time: **Agent 20 — 58 days**
- Slowest average selling time: **Agent 17 — 75 days**

Each agent shown had 30 sales, so revenue differences were primarily driven by average sale price.

---

# 10. Property-type analysis
```sql
USE RealEstateAnalytics;

SELECT
    p.PropertyType,
    COUNT_BIG(s.SaleID) AS SaleCount,
    CAST(SUM(s.SalePrice) AS decimal(16, 2))
        AS TotalSalesRevenue,
    CAST(AVG(s.SalePrice) AS decimal(14, 2))
        AS AverageSalePrice,
    CAST(AVG(CAST(p.SquareFeet AS decimal(12, 2)))
        AS decimal(12, 2)) AS AverageSquareFeet,
    CAST(AVG(s.SalePrice / NULLIF(p.SquareFeet, 0))
        AS decimal(12, 2)) AS AverageSalePricePerSqFt,
    CAST(AVG(CAST(l.DaysOnMarket AS decimal(10, 2)))
        AS decimal(10, 2)) AS AverageDaysOnMarket,
    CAST(AVG(s.SalePrice / NULLIF(l.ListPrice, 0) * 100)
        AS decimal(6, 2)) AS AverageSaleToListPercent
FROM dbo.DimProperty AS p
INNER JOIN dbo.FactListing AS l
    ON l.PropertyID = p.PropertyID
INNER JOIN dbo.FactSale AS s
    ON s.ListingID = l.ListingID
GROUP BY
    p.PropertyType
ORDER BY
    TotalSalesRevenue DESC;
```

## Key results

| Property Type | Average Sale Price | Price per Sq. Ft. | Average DOM |
|---|---:|---:|---:|
| Townhouse | $522,549.57 | $297.33 | 67.50 |
| Single Family | $505,536.28 | **$298.22** | 66.50 |
| Condo | $489,576.14 | $282.54 | **65.50** |

Townhouses produced the highest total revenue, single-family homes had the highest price per square foot, and condos sold fastest.

---

# 11. Initial profitability analysis

The initial profitability model used property expenses:
```sql
USE RealEstateAnalytics;

WITH PropertyExpenses AS
(
    SELECT
        PropertyID,
        SUM(Amount) AS TotalPropertyExpense
    FROM dbo.FactExpense
    GROUP BY PropertyID
),
SaleProfit AS
(
    SELECT
        s.SaleID,
        p.PropertyType,
        s.SalePrice,
        COALESCE(pe.TotalPropertyExpense, 0)
            AS TotalPropertyExpense,
        s.SalePrice
            - COALESCE(pe.TotalPropertyExpense, 0)
            AS EstimatedGrossProfit
    FROM dbo.FactSale AS s
    INNER JOIN dbo.FactListing AS l
        ON l.ListingID = s.ListingID
    INNER JOIN dbo.DimProperty AS p
        ON p.PropertyID = l.PropertyID
    LEFT JOIN PropertyExpenses AS pe
        ON pe.PropertyID = p.PropertyID
)
SELECT
    PropertyType,
    COUNT_BIG(*) AS SaleCount,
    CAST(SUM(SalePrice) AS decimal(16, 2))
        AS TotalSalesRevenue,
    CAST(SUM(TotalPropertyExpense) AS decimal(16, 2))
        AS TotalExpenses,
    CAST(SUM(EstimatedGrossProfit) AS decimal(16, 2))
        AS EstimatedGrossProfit,
    CAST(AVG(EstimatedGrossProfit) AS decimal(14, 2))
        AS AverageGrossProfit,
    CAST(
        SUM(EstimatedGrossProfit)
        / NULLIF(SUM(SalePrice), 0) * 100
        AS decimal(6, 2)
    ) AS EstimatedProfitMarginPercent
FROM SaleProfit
GROUP BY
    PropertyType
ORDER BY
    EstimatedGrossProfit DESC;
```

This produced margins above 99% because the expense data was small compared with the sales revenue.

A modeling issue was identified: property-level expenses could be counted repeatedly if the same property had multiple sales.

---

# 12. Data-quality validation
```sql
USE RealEstateAnalytics;

SELECT
    'Listings with invalid prices' AS IssueType,
    COUNT_BIG(*) AS IssueCount
FROM dbo.FactListing
WHERE ListPrice <= 0

UNION ALL

SELECT
    'Sales with invalid prices',
    COUNT_BIG(*)
FROM dbo.FactSale
WHERE SalePrice <= 0

UNION ALL

SELECT
    'Sales closing before contract',
    COUNT_BIG(*)
FROM dbo.FactSale
WHERE CloseDate < ContractDate

UNION ALL

SELECT
    'Contracts before listings',
    COUNT_BIG(*)
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
WHERE s.ContractDate < l.ListDate

UNION ALL

SELECT
    'Sold listings without days on market',
    COUNT_BIG(*)
FROM dbo.FactListing
WHERE Status = 'Sold'
  AND DaysOnMarket IS NULL

UNION ALL

SELECT
    'Negative or zero expenses',
    COUNT_BIG(*)
FROM dbo.FactExpense
WHERE Amount <= 0

UNION ALL

SELECT
    'Properties without a location',
    COUNT_BIG(*)
FROM dbo.DimProperty AS p
LEFT JOIN dbo.DimLocation AS loc
    ON loc.LocationID = p.LocationID
WHERE loc.LocationID IS NULL;
```

## Validation results

All checks returned zero:

| Check | Issues |
|---|---:|
| Invalid listing prices | 0 |
| Invalid sale prices | 0 |
| Sales closing before contract | 0 |
| Contracts before listing dates | 0 |
| Sold listings without DOM | 0 |
| Negative or zero expenses | 0 |
| Properties without locations | 0 |

The dataset passed the implemented data-quality checks.

---

# 13. Executive KPI query
```sql
USE RealEstateAnalytics;

WITH ListingKPIs AS
(
    SELECT
        COUNT_BIG(*) AS TotalListings,
        SUM(CASE WHEN Status = 'Sold' THEN 1 ELSE 0 END)
            AS SoldListings,
        SUM(CASE WHEN Status = 'Active' THEN 1 ELSE 0 END)
            AS ActiveListings,
        SUM(CASE WHEN Status = 'Withdrawn' THEN 1 ELSE 0 END)
            AS WithdrawnListings,
        CAST(AVG(ListPrice) AS decimal(14, 2))
            AS AverageListPrice,
        CAST(AVG(CASE
            WHEN Status = 'Sold'
            THEN CAST(DaysOnMarket AS decimal(10, 2))
        END) AS decimal(10, 2))
            AS AverageDaysOnMarket
    FROM dbo.FactListing
),
SalesKPIs AS
(
    SELECT
        COUNT_BIG(*) AS TotalSales,
        CAST(SUM(SalePrice) AS decimal(16, 2))
            AS TotalSalesRevenue,
        CAST(AVG(SalePrice) AS decimal(14, 2))
            AS AverageSalePrice,
        CAST(AVG(SalePrice / NULLIF(l.ListPrice, 0) * 100)
            AS decimal(6, 2))
            AS AverageSaleToListPercent
    FROM dbo.FactSale AS s
    INNER JOIN dbo.FactListing AS l
        ON l.ListingID = s.ListingID
),
ExpenseKPIs AS
(
    SELECT
        CAST(SUM(Amount) AS decimal(16, 2))
            AS TotalExpenses
    FROM dbo.FactExpense
)
SELECT
    l.TotalListings,
    l.SoldListings,
    l.ActiveListings,
    l.WithdrawnListings,
    s.TotalSales,
    CAST(
        l.SoldListings * 100.0
        / NULLIF(l.TotalListings, 0)
        AS decimal(6, 2)
    ) AS SaleConversionPercent,
    l.AverageListPrice,
    s.AverageSalePrice,
    s.TotalSalesRevenue,
    e.TotalExpenses,
    CAST(
        s.TotalSalesRevenue - e.TotalExpenses
        AS decimal(16, 2)
    ) AS EstimatedNetRevenue,
    l.AverageDaysOnMarket,
    s.AverageSaleToListPercent
FROM ListingKPIs AS l
CROSS JOIN SalesKPIs AS s
CROSS JOIN ExpenseKPIs AS e;
```

## KPI results

| KPI | Result |
|---|---:|
| Total listings | 600 |
| Sold listings | 360 |
| Active listings | 120 |
| Withdrawn listings | 120 |
| Total sales | 360 |
| Sale conversion rate | 60.00% |
| Average list price | $525,868.50 |
| Average sale price | $505,887.33 |
| Total sales revenue | $182,119,439.40 |
| Total property expenses | $836,150.00 |
| Estimated net revenue | $181,283,289.40 |
| Average DOM | 66.50 |
| Average sale-to-list percentage | 99.50% |

---

# 14. Transaction-cost population

The sale-level transaction-cost table was populated using a set-based statement with:

- Seller commission
- Seller closing costs
- Buyer financing costs
- Seller transfer tax

The operation inserted:
```plaintext
1,440 rows
```

The total transaction-cost amount was:
```plaintext
$17,301,346.91
```

The model distinguishes between seller-paid and buyer-paid costs.

---

# 15. Seller-level profitability query
```sql
USE RealEstateAnalytics;

WITH SaleCosts AS
(
    SELECT
        SaleID,
        SUM(Amount) AS SellerTransactionCosts
    FROM dbo.FactTransactionCost
    WHERE PaidBy = 'Seller'
    GROUP BY SaleID
),
PropertyCosts AS
(
    SELECT
        PropertyID,
        SUM(Amount) AS PropertyCosts
    FROM dbo.FactExpense
    GROUP BY PropertyID
)
SELECT
    s.SaleID,
    p.PropertyType,
    s.SalePrice,
    COALESCE(sc.SellerTransactionCosts, 0)
        AS SellerTransactionCosts,
    COALESCE(pc.PropertyCosts, 0)
        AS PropertyCosts,
    s.SalePrice
        - COALESCE(sc.SellerTransactionCosts, 0)
        - COALESCE(pc.PropertyCosts, 0)
        AS EstimatedSellerNetProfit
FROM dbo.FactSale AS s
INNER JOIN dbo.FactListing AS l
    ON l.ListingID = s.ListingID
INNER JOIN dbo.DimProperty AS p
    ON p.PropertyID = l.PropertyID
LEFT JOIN SaleCosts AS sc
    ON sc.SaleID = s.SaleID
LEFT JOIN PropertyCosts AS pc
    ON pc.PropertyID = p.PropertyID;
```

This query returned 360 sale-level results.

A further modeling issue was identified: the full property cost could be subtracted from every sale associated with the property. The final query corrected this by allocating property costs across the property's sales.

---

# 16. Corrected profitability query
```sql
USE RealEstateAnalytics;

WITH SellerSaleCosts AS
(
    SELECT
        SaleID,
        SUM(Amount) AS SellerTransactionCosts
    FROM dbo.FactTransactionCost
    WHERE PaidBy = 'Seller'
    GROUP BY SaleID
),
PropertyCosts AS
(
    SELECT
        PropertyID,
        SUM(Amount) AS TotalPropertyCosts
    FROM dbo.FactExpense
    GROUP BY PropertyID
),
PropertySales AS
(
    SELECT
        l.PropertyID,
        COUNT_BIG(*) AS PropertySaleCount
    FROM dbo.FactSale AS s
    INNER JOIN dbo.FactListing AS l
        ON l.ListingID = s.ListingID
    GROUP BY
        l.PropertyID
),
SaleProfit AS
(
    SELECT
        p.PropertyType,
        s.SalePrice,
        COALESCE(ssc.SellerTransactionCosts, 0)
            AS SellerTransactionCosts,
        COALESCE(
            pc.TotalPropertyCosts
            / NULLIF(ps.PropertySaleCount, 0),
            0
        ) AS AllocatedPropertyCosts
    FROM dbo.FactSale AS s
    INNER JOIN dbo.FactListing AS l
        ON l.ListingID = s.ListingID
    INNER JOIN dbo.DimProperty AS p
        ON p.PropertyID = l.PropertyID
    LEFT JOIN SellerSaleCosts AS ssc
        ON ssc.SaleID = s.SaleID
    LEFT JOIN PropertyCosts AS pc
        ON pc.PropertyID = p.PropertyID
    LEFT JOIN PropertySales AS ps
        ON ps.PropertyID = p.PropertyID
)
SELECT
    PropertyType,
    COUNT_BIG(*) AS SaleCount,
    CAST(SUM(SalePrice) AS decimal(16, 2))
        AS TotalSalesRevenue,
    CAST(SUM(SellerTransactionCosts) AS decimal(16, 2))
        AS TotalSellerTransactionCosts,
    CAST(SUM(AllocatedPropertyCosts) AS decimal(16, 2))
        AS TotalAllocatedPropertyCosts,
    CAST(
        SUM(
            SalePrice
            - SellerTransactionCosts
            - AllocatedPropertyCosts
        ) AS decimal(16, 2)
    ) AS EstimatedSellerNetProfit,
    CAST(
        AVG(
            SalePrice
            - SellerTransactionCosts
            - AllocatedPropertyCosts
        ) AS decimal(14, 2)
    ) AS AverageSellerNetProfit,
    CAST(
        SUM(
            SalePrice
            - SellerTransactionCosts
            - AllocatedPropertyCosts
        )
        / NULLIF(SUM(SalePrice), 0) * 100
        AS decimal(6, 2)
    ) AS EstimatedNetMarginPercent
FROM SaleProfit
GROUP BY
    PropertyType
ORDER BY
    EstimatedSellerNetProfit DESC;
```

## Final profitability results

| Property Type | Revenue | Seller Costs | Property Costs | Net Profit | Margin |
|---|---:|---:|---:|---:|---:|
| Townhouse | $62.71M | $4.70M | $167,050 | **$57.84M** | **92.23%** |
| Single Family | $60.66M | $4.55M | $167,125 | $55.95M | 92.22% |
| Condo | $58.75M | $4.41M | $168,100 | $54.17M | 92.21% |

## Overall profitability

- Estimated seller net profit: approximately **$167.96 million**
- Estimated overall margin: approximately **92.22%**
- Townhouses produced the highest estimated profit.
- Condos produced the lowest estimated profit.
- Transaction costs were the primary expense category.

---

# 17. Dashboard preparation

The SQL work produced dashboard-ready datasets for:

- Executive KPIs
- Monthly sales trends
- Neighborhood performance
- Agent performance
- Property-type performance
- Listing status
- Seller profitability

## Recommended dashboard cards

- Total listings
- Sold listings
- Active listings
- Sale conversion rate
- Total sales revenue
- Average sale price
- Average days on market
- Average sale-to-list percentage
- Seller transaction costs
- Property expenses
- Estimated seller net profit
- Estimated net margin

## Recommended visuals

| Visual | Data |
|---|---|
| KPI cards | Executive KPI query |
| Line chart | Monthly sales revenue |
| Bar chart | Average sale price by neighborhood |
| Bar chart | Revenue by agent |
| Column chart | Profit by property type |
| Donut chart | Listing status |
| Scatter chart | Sale price versus days on market |
| Matrix | Neighborhood and property-type KPIs |

The database can be connected to Power BI using:
```plaintext
Server: SOLUTION
Database: RealEstateAnalytics
```

---

# 18. Current project status

## Completed

- SQL Server installation verified
- `RealEstateAnalytics` database created
- Dimensional data model created
- Synthetic data generated
- 600 listings created
- 360 sales created
- 750 property expenses created
- 1,440 transaction costs created
- Neighborhood analysis completed
- Monthly analysis completed
- Agent analysis completed
- Property-type analysis completed
- Profitability analysis completed
- Data-quality validation completed
- KPI query created
- Seller-cost allocation corrected
- Dashboard dataset preparation completed

## Remaining production improvements

The current data is synthetic and should be enhanced before production use:

- Add acquisition cost or original property basis
- Add mortgage principal and interest
- Add vacancy costs
- Add repair and renovation costs
- Add insurance and utilities
- Add management fees
- Add realistic tax calculations
- Add market-specific transaction fees
- Add actual property ownership periods
- Add historical listing-status changes
- Add a proper date bridge for multiple date roles
- Add row-level security if multiple dashboard users are involved
- Create documented views or stored procedures for dashboard consumption

The analysis pipeline is complete through the dashboard-preparation stage.

___

## :bust_in_silhouette:
provide the report as pdf, or .md or .sql so i can easily download and save for further use
## :speech_balloon: SSMS
 1. Modifying RealEstateAnalytics_Project_Report.md
 1. Modifying RealEstateAnalytics_Project_Report.md
 1. Modifying RealEstateAnalytics_Project_Report.md
I attempted to create `RealEstateAnalytics_Project_Report.md` in the workspace, but the workspace file tool returned an unexpected error, so no downloadable file was created.

You can save the complete report from the previous response as:
```plaintext
RealEstateAnalytics_Project_Report.md
```

In SSMS or a text editor:

1. Copy the report content.
2. Create a new file named `RealEstateAnalytics_Project_Report.md`.
3. Paste the content.
4. Save it as **UTF-8**.

Markdown is the best format because it preserves:

- Headings
- Tables
- SQL code blocks
- Analysis results
- Dashboard recommendations
- Production notes

The report can later be converted to PDF from a Markdown editor or browser using **Print → Save as PDF**.

___

## :bust_in_silhouette:
great, can I have another data analysis from other ecosystem like Finace/Account
## :speech_balloon: SSMS
Yes. A similar SQL Server project can be created for **finance and accounting analytics** using synthetic data.

## Recommended project: Finance & Accounting Analytics

### Dataset areas

- General ledger
- Chart of accounts
- Journal entries
- Accounts payable
- Accounts receivable
- Customers and vendors
- Invoices and payments
- Budgets and actuals
- Departments and cost centers
- Payroll summaries
- Bank transactions
- Financial periods

### Suggested tables

| Table | Purpose |
|---|---|
| `DimDate` | Financial year, quarter, month, period |
| `DimAccount` | Account number, account type, account category |
| `DimDepartment` | Department and cost center |
| `DimCustomer` | Customer master data |
| `DimVendor` | Vendor master data |
| `FactJournalEntry` | Debit and credit transactions |
| `FactInvoice` | Customer and vendor invoices |
| `FactPayment` | Payment transactions |
| `FactBudget` | Budgeted amounts |
| `FactBankTransaction` | Deposits, withdrawals, and reconciliation |
| `FactPayroll` | Payroll summaries |

### Analysis stages

1. Data generation
2. Data-quality validation
3. Trial balance validation
4. General ledger analysis
5. Revenue and expense analysis
6. Accounts receivable aging
7. Accounts payable aging
8. Budget-versus-actual analysis
9. Cash-flow analysis
10. Profit and loss reporting
11. Balance sheet reporting
12. Financial KPI dashboard
13. Forecasting and variance analysis

### Example finance KPIs

- Total revenue
- Total expenses
- Gross profit
- Net profit
- Profit margin
- Accounts receivable balance
- Accounts payable balance
- Cash balance
- Current ratio
- Budget variance
- Days sales outstanding
- Days payable outstanding

A new database such as `FinanceAnalytics` would be preferable so the real-estate project remains unchanged.

**Confirm whether to create a synthetic `FinanceAnalytics` database with approximately 10,000 accounting transactions and complete analysis queries.**

___

## :bust_in_silhouette:
yes please, kindly proceed
## :speech_balloon: SSMS

1. Ran mssql_connect_server :white_check_mark:
1. Ran oe_get_servers :white_check_mark:
1. Ran oe_connect_server :white_check_mark:
1. Ran mssql_connect_server :white_check_mark:

1. Ran mssql_execute_query :white_check_mark:
1. Ran mssql_execute_query :white_check_mark:
1. Ran mssql_execute_query :white_check_mark:
1. Ran mssql_execute_query :white_check_mark:
The `FinanceAnalytics` database was created and populated successfully on server `SOLUTION`.

## Generated finance dataset

| Table | Rows |
|---|---:|
| `DimDate` | 731 |
| `DimAccount` | 15 |
| `DimDepartment` | 8 |
| `DimCustomer` | 100 |
| `DimVendor` | 50 |
| `FactJournalEntry` | 10,000 |
| `FactInvoice` | 500 |
| `FactPayment` | 416 |
| `FactBudget` | 768 |
| `FactBankTransaction` | 1,000 |

## Validation

- Journal entries: **10,000**
- Journal batches checked: **5,000**
- Unbalanced journal batches: **0**
- Foreign-key relationships and table creation completed successfully.

## Finance model coverage

The database supports:

- Trial balance
- General ledger analysis
- Revenue and expense analysis
- Accounts receivable aging
- Invoice payment analysis
- Budget versus actual reporting
- Cash-flow analysis
- Bank reconciliation
- Department and cost-center analysis
- Customer and vendor analysis

## First analysis query: trial balance

Run this in a query window connected to `FinanceAnalytics`:
```sql
USE FinanceAnalytics;

SELECT
    a.AccountNumber,
    a.AccountName,
    a.AccountType,
    a.AccountCategory,
    CAST(SUM(j.Debit) AS decimal(16, 2)) AS TotalDebits,
    CAST(SUM(j.Credit) AS decimal(16, 2)) AS TotalCredits,
    CAST(SUM(j.Debit - j.Credit) AS decimal(16, 2))
        AS NetBalance
FROM dbo.FactJournalEntry AS j
INNER JOIN dbo.DimAccount AS a
    ON a.AccountID = j.AccountID
GROUP BY
    a.AccountNumber,
    a.AccountName,
    a.AccountType,
    a.AccountCategory
ORDER BY
    a.AccountNumber;
```

The next recommended analyses are:

1. Trial balance
2. Profit and loss statement
3. Accounts receivable aging
4. Budget versus actual
5. Cash-flow summary
6. Department profitability
7. Financial KPI dashboard

___

## :bust_in_silhouette:
(9 rows affected)

Completion time: 2026-12-08T14:59:44.7162913+01:00
## :speech_balloon: SSMS
`(9 rows affected)` is informational, not an error.

The trial-balance query returned nine accounts because only nine accounts currently have journal activity. The remaining accounts exist in `DimAccount` but have no journal entries in the generated dataset.

To display all 15 accounts, including zero-balance accounts, use `DimAccount` as the starting table:
```sql
USE FinanceAnalytics;

SELECT
    a.AccountNumber,
    a.AccountName,
    a.AccountType,
    a.AccountCategory,
    CAST(COALESCE(SUM(j.Debit), 0) AS decimal(16, 2))
        AS TotalDebits,
    CAST(COALESCE(SUM(j.Credit), 0) AS decimal(16, 2))
        AS TotalCredits,
    CAST(COALESCE(SUM(j.Debit - j.Credit), 0) AS decimal(16, 2))
        AS NetBalance
FROM dbo.DimAccount AS a
LEFT JOIN dbo.FactJournalEntry AS j
    ON j.AccountID = a.AccountID
GROUP BY
    a.AccountNumber,
    a.AccountName,
    a.AccountType,
    a.AccountCategory
ORDER BY
    a.AccountNumber;
```

The `LEFT JOIN` ensures that unused accounts are still included with zero balances.

___

## :bust_in_silhouette:
(15 rows affected)

Completion time: 2026-12-08T15:05:14.3875719+01:00
## :speech_balloon: SSMS
The query succeeded and returned all **15 chart-of-account records**, including accounts with no journal activity.

This confirms:

- `DimAccount` contains 15 accounts.
- The `LEFT JOIN` correctly includes zero-balance accounts.
- No SQL error occurred.

## Next step: Profit and Loss statement

Run:
```sql
USE FinanceAnalytics;

SELECT
    a.AccountCategory,
    a.AccountNumber,
    a.AccountName,
    CAST(SUM(j.Credit - j.Debit) AS decimal(16, 2))
        AS NetAmount
FROM dbo.FactJournalEntry AS j
INNER JOIN dbo.DimAccount AS a
    ON a.AccountID = j.AccountID
WHERE a.AccountType IN ('Revenue', 'Expense')
GROUP BY
    a.AccountCategory,
    a.AccountNumber,
    a.AccountName
ORDER BY
    a.AccountType,
    a.AccountNumber;
```

This identifies revenue and expense balances for the income statement.

For a summarized version:
```sql
USE FinanceAnalytics;

SELECT
    a.AccountType,
    CAST(SUM(
        CASE
            WHEN a.AccountType = 'Revenue'
                THEN j.Credit - j.Debit
            ELSE j.Debit - j.Credit
        END
    ) AS decimal(16, 2)) AS TotalAmount
FROM dbo.FactJournalEntry AS j
INNER JOIN dbo.DimAccount AS a
    ON a.AccountID = j.AccountID
WHERE a.AccountType IN ('Revenue', 'Expense')
GROUP BY
    a.AccountType
ORDER BY
    a.AccountType;
```

The difference between total revenue and total expenses represents **net income**.

___

## :bust_in_silhouette:
Msg 8127, Level 16, State 1, Line 18
Column "dbo.DimAccount.AccountType" is invalid in the ORDER BY clause because it is not contained in either an aggregate function or the GROUP BY clause.

Completion time: 2026-12-08T15:07:36.8594910+01:00
## :speech_balloon: SSMS
The error is from the **detailed Profit and Loss query**. It orders by `a.AccountType`, but `AccountType` was not included in the `SELECT` list or grouping.

Use this corrected query:
```sql
USE FinanceAnalytics;

SELECT
    a.AccountType,
    a.AccountCategory,
    a.AccountNumber,
    a.AccountName,
    CAST(SUM(j.Credit - j.Debit) AS decimal(16, 2))
        AS NetAmount
FROM dbo.FactJournalEntry AS j
INNER JOIN dbo.DimAccount AS a
    ON a.AccountID = j.AccountID
WHERE a.AccountType IN ('Revenue', 'Expense')
GROUP BY
    a.AccountType,
    a.AccountCategory,
    a.AccountNumber,
    a.AccountName
ORDER BY
    CASE
        WHEN a.AccountType = 'Revenue' THEN 1
        WHEN a.AccountType = 'Expense' THEN 2
        ELSE 3
    END,
    a.AccountNumber;
```

The issue was not with the accounting data. It was only an `ORDER BY` grouping rule: columns used for ordering must be selected or included in the grouping when aggregation is used.

___

## :bust_in_silhouette:
Revenue	Operating Revenue	4000	Sales Revenue	6775250.00
Revenue	Operating Revenue	4100	Service Revenue	3437125.00
Expense	Operating Expense	5000	Salaries Expense	-3332000.00
Expense	Operating Expense	5100	Rent Expense	-3435125.00
Expense	Cost of Sales	5400	Cost of Goods Sold	-3333000.00
## :speech_balloon: SSMS
## Profit and Loss interpretation

### Revenue

| Account | Amount |
|---|---:|
| Sales Revenue | $6,775,250 |
| Service Revenue | $3,437,125 |
| **Total Revenue** | **$10,212,375** |

### Expenses

Expense balances appear negative because the query calculates:
```sql
Credit - Debit
```

For expenses, debit balances should be displayed as positive expense amounts:

| Account | Expense |
|---|---:|
| Salaries Expense | $3,332,000 |
| Rent Expense | $3,435,125 |
| Cost of Goods Sold | $3,333,000 |
| **Total Expenses** | **$10,100,125** |

### Net income
```plaintext
Total Revenue - Total Expenses
= $10,212,375 - $10,100,125
= $112,250
```

### Net profit margin
```plaintext
$112,250 / $10,212,375 × 100 = 1.10%
```

The business is profitable, but the margin is low because expenses consume approximately **98.90% of revenue**.

## Recommended summary query
```sql
USE FinanceAnalytics;

WITH ProfitLoss AS
(
    SELECT
        a.AccountType,
        SUM(
            CASE
                WHEN a.AccountType = 'Revenue'
                    THEN j.Credit - j.Debit
                WHEN a.AccountType = 'Expense'
                    THEN j.Debit - j.Credit
            END
        ) AS Amount
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    WHERE a.AccountType IN ('Revenue', 'Expense')
    GROUP BY
        a.AccountType
)
SELECT
    SUM(CASE WHEN AccountType = 'Revenue' THEN Amount ELSE 0 END)
        AS TotalRevenue,
    SUM(CASE WHEN AccountType = 'Expense' THEN Amount ELSE 0 END)
        AS TotalExpenses,
    SUM(CASE WHEN AccountType = 'Revenue' THEN Amount ELSE -Amount END)
        AS NetIncome,
    CAST(
        SUM(CASE WHEN AccountType = 'Revenue' THEN Amount ELSE -Amount END)
        / NULLIF(SUM(CASE WHEN AccountType = 'Revenue' THEN Amount ELSE 0 END), 0)
        * 100
        AS decimal(10, 2)
    ) AS NetProfitMarginPercent
FROM ProfitLoss;
```

The next analysis should be **accounts receivable aging** using `FactInvoice` and `FactPayment`.

___

## :bust_in_silhouette:
10212375.00	10100125.00	112250.00	1.10
## :speech_balloon: SSMS
The summary is correct:

| KPI | Result |
|---|---:|
| Total revenue | $10,212,375 |
| Total expenses | $10,100,125 |
| Net income | $112,250 |
| Net profit margin | 1.10% |

The accounting dataset is balanced and the Profit and Loss calculation is working correctly.

## Next analysis: Accounts Receivable aging

Use a fixed reporting date because the synthetic data ends in 2024:
```sql
USE FinanceAnalytics;

DECLARE @AsOfDate date = '2024-12-31';

SELECT
    CASE
        WHEN DATEDIFF(day, i.DueDate, @AsOfDate) <= 0
            THEN 'Current'
        WHEN DATEDIFF(day, i.DueDate, @AsOfDate) BETWEEN 1 AND 30
            THEN '1-30 Days'
        WHEN DATEDIFF(day, i.DueDate, @AsOfDate) BETWEEN 31 AND 60
            THEN '31-60 Days'
        WHEN DATEDIFF(day, i.DueDate, @AsOfDate) BETWEEN 61 AND 90
            THEN '61-90 Days'
        ELSE '90+ Days'
    END AS AgingBucket,
    COUNT_BIG(*) AS InvoiceCount,
    CAST(SUM(i.InvoiceAmount) AS decimal(16, 2))
        AS TotalInvoiceAmount,
    CAST(SUM(i.PaidAmount) AS decimal(16, 2))
        AS TotalPaidAmount,
    CAST(SUM(i.InvoiceAmount - i.PaidAmount) AS decimal(16, 2))
        AS OutstandingAmount
FROM dbo.FactInvoice AS i
GROUP BY
    CASE
        WHEN DATEDIFF(day, i.DueDate, @AsOfDate) <= 0
            THEN 'Current'
        WHEN DATEDIFF(day, i.DueDate, @AsOfDate) BETWEEN 1 AND 30
            THEN '1-30 Days'
        WHEN DATEDIFF(day, i.DueDate, @AsOfDate) BETWEEN 31 AND 60
            THEN '31-60 Days'
        WHEN DATEDIFF(day, i.DueDate, @AsOfDate) BETWEEN 61 AND 90
            THEN '61-90 Days'
        ELSE '90+ Days'
    END
ORDER BY
    CASE AgingBucket
        WHEN 'Current' THEN 1
        WHEN '1-30 Days' THEN 2
        WHEN '31-60 Days' THEN 3
        WHEN '61-90 Days' THEN 4
        WHEN '90+ Days' THEN 5
    END;
```

This measures:

- Invoice count
- Total billed amount
- Amount already paid
- Outstanding receivables
- Aging of unpaid invoices

___

## :bust_in_silhouette:
Msg 207, Level 16, State 1, Line 38
Invalid column name 'AgingBucket'.
Msg 207, Level 16, State 1, Line 38
Invalid column name 'AgingBucket'.
Msg 207, Level 16, State 1, Line 38
Invalid column name 'AgingBucket'.
Msg 207, Level 16, State 1, Line 38
Invalid column name 'AgingBucket'.
Msg 207, Level 16, State 1, Line 38
Invalid column name 'AgingBucket'.

Completion time: 2026-12-08T15:26:44.4225332+01:00
## :speech_balloon: SSMS
`AgingBucket` is a calculated alias. SQL Server cannot reference that alias inside the `CASE AgingBucket` expression in the same query block.

Use a CTE to calculate the bucket first:
```sql
USE FinanceAnalytics;

DECLARE @AsOfDate date = '2024-12-31';

WITH InvoiceAging AS
(
    SELECT
        i.InvoiceID,
        i.InvoiceAmount,
        i.PaidAmount,
        i.InvoiceAmount - i.PaidAmount AS OutstandingAmount,
        CASE
            WHEN DATEDIFF(day, i.DueDate, @AsOfDate) <= 0
                THEN 'Current'
            WHEN DATEDIFF(day, i.DueDate, @AsOfDate) BETWEEN 1 AND 30
                THEN '1-30 Days'
            WHEN DATEDIFF(day, i.DueDate, @AsOfDate) BETWEEN 31 AND 60
                THEN '31-60 Days'
            WHEN DATEDIFF(day, i.DueDate, @AsOfDate) BETWEEN 61 AND 90
                THEN '61-90 Days'
            ELSE '90+ Days'
        END AS AgingBucket
    FROM dbo.FactInvoice AS i
)
SELECT
    AgingBucket,
    COUNT_BIG(*) AS InvoiceCount,
    CAST(SUM(InvoiceAmount) AS decimal(16, 2))
        AS TotalInvoiceAmount,
    CAST(SUM(PaidAmount) AS decimal(16, 2))
        AS TotalPaidAmount,
    CAST(SUM(OutstandingAmount) AS decimal(16, 2))
        AS OutstandingAmount
FROM InvoiceAging
GROUP BY
    AgingBucket
ORDER BY
    CASE AgingBucket
        WHEN 'Current' THEN 1
        WHEN '1-30 Days' THEN 2
        WHEN '31-60 Days' THEN 3
        WHEN '61-90 Days' THEN 4
        WHEN '90+ Days' THEN 5
    END;
```

The CTE creates `AgingBucket` before the outer query groups and sorts by it.

___

## :bust_in_silhouette:
Current	26	198125.00	121468.75	76656.25
1-30 Days	30	286875.00	172187.50	114687.50
31-60 Days	30	324375.00	189062.50	135312.50
61-90 Days	30	301875.00	175937.50	125937.50
90+ Days	384	3727500.00	2195500.00	1532000.00
## :speech_balloon: SSMS
## Accounts Receivable aging analysis

| Aging bucket | Invoices | Invoiced | Paid | Outstanding |
|---|---:|---:|---:|---:|
| Current | 26 | $198,125.00 | $121,468.75 | $76,656.25 |
| 1–30 days | 30 | $286,875.00 | $172,187.50 | $114,687.50 |
| 31–60 days | 30 | $324,375.00 | $189,062.50 | $135,312.50 |
| 61–90 days | 30 | $301,875.00 | $175,937.50 | $125,937.50 |
| 90+ days | 384 | $3,727,500.00 | $2,195,500.00 | **$1,532,000.00** |
| **Total** | **500** | **$4,838,750.00** | **$2,854,156.25** | **$1,984,593.75** |

### Key findings

- Total outstanding receivables: **$1,984,593.75**
- Collection rate: approximately **59.00%**
- Approximately **77.20% of outstanding receivables** are more than 90 days old.
- The 90+ day balance is the primary collection risk.
- Only 26 invoices are currently within terms.

The large 90+ day balance is caused partly by the synthetic invoice dates and the fixed reporting date of `2024-12-31`.

## Next analysis: cash-flow summary
```sql
USE FinanceAnalytics;

SELECT
    DATEFROMPARTS(YEAR(TransactionDate), MONTH(TransactionDate), 1)
        AS CashMonth,
    SUM(CASE
        WHEN TransactionType = 'Deposit' THEN Amount
        ELSE 0
    END) AS TotalDeposits,
    SUM(CASE
        WHEN TransactionType = 'Withdrawal' THEN Amount
        ELSE 0
    END) AS TotalWithdrawals,
    SUM(CASE
        WHEN TransactionType = 'Deposit' THEN Amount
        WHEN TransactionType = 'Withdrawal' THEN -Amount
        ELSE 0
    END) AS NetCashFlow,
    COUNT_BIG(*) AS TransactionCount,
    SUM(CASE WHEN Reconciled = 1 THEN 1 ELSE 0 END)
        AS ReconciledTransactions,
    SUM(CASE WHEN Reconciled = 0 THEN 1 ELSE 0 END)
        AS UnreconciledTransactions
FROM dbo.FactBankTransaction
GROUP BY
    DATEFROMPARTS(YEAR(TransactionDate), MONTH(TransactionDate), 1)
ORDER BY
    CashMonth;
```

This will measure monthly deposits, withdrawals, net cash flow, and bank reconciliation status.

___

## :bust_in_silhouette:
2023-01-01	85000.00	88750.00	-3750.00	30	24	6
2023-02-01	64500.00	68000.00	-3500.00	28	23	5
2023-03-01	67500.00	72000.00	-4500.00	31	25	6
2023-04-01	95000.00	101250.00	-6250.00	30	24	6
2023-05-01	88000.00	88750.00	-750.00	31	24	7
2023-06-01	72500.00	76250.00	-3750.00	30	24	6
2023-07-01	60000.00	74000.00	-14000.00	31	25	6
2023-08-01	100000.00	93750.00	6250.00	31	25	6
2023-09-01	87500.00	91250.00	-3750.00	30	24	6
2023-10-01	75000.00	86000.00	-11000.00	31	25	6
2023-11-01	62500.00	68750.00	-6250.00	30	24	6
2023-12-01	92000.00	86250.00	5750.00	31	25	6
2024-01-01	90000.00	98000.00	-8000.00	31	24	7
2024-02-01	77500.00	77000.00	500.00	29	24	5
2024-03-01	65000.00	78000.00	-13000.00	31	24	7
2024-04-01	170000.00	173000.00	-3000.00	56	44	12
2024-05-01	178000.00	180000.00	-2000.00	62	50	12
2024-06-01	147500.00	155000.00	-7500.00	60	48	12
2024-07-01	142500.00	160000.00	-17500.00	62	50	12
2024-08-01	172000.00	170000.00	2000.00	62	50	12
2024-09-01	177500.00	185000.00	-7500.00	60	48	12
2024-10-01	152500.00	174000.00	-21500.00	62	50	12
2024-11-01	137500.00	140000.00	-2500.00	60	48	12
2024-12-01	165500.00	165000.00	500.00	61	48	13
## :speech_balloon: SSMS
## Cash-flow analysis

### Overall result

- Total net cash flow across the dataset: **-$125,000**
- 2023 net cash flow: **-$45,500**
- 2024 net cash flow: **-$79,500**
- Total transactions: **1,000**
- Reconciled transactions: **800**
- Unreconciled transactions: **200**
- Reconciliation rate: **80%**

### Key observations

- The cash flow is negative in most months.
- Positive cash-flow months were:
  - August 2023: **+$6,250**
  - December 2023: **+$5,750**
  - February 2024: **+$500**
  - August 2024: **+$2,000**
  - December 2024: **+$500**
- Largest monthly deficit: October 2024, **-$21,500**
- Second-largest deficit: July 2024, **-$17,500**
- Monthly transaction volume increased significantly beginning in April 2024.
- The 80% reconciliation rate indicates that 20% of bank transactions remain unreconciled.

Because this is synthetic data, the increase in transaction volume and repeated monthly patterns are generated rather than market-driven.

## Next analysis: Budget versus actual

Run:
```sql
USE FinanceAnalytics;

WITH Actuals AS
(
    SELECT
        DATEFROMPARTS(
            YEAR(d.FullDate),
            MONTH(d.FullDate),
            1
        ) AS PeriodStart,
        j.AccountID,
        j.DepartmentID,
        CAST(SUM(
            CASE
                WHEN a.AccountType = 'Revenue'
                    THEN j.Credit - j.Debit
                WHEN a.AccountType = 'Expense'
                    THEN j.Debit - j.Credit
                ELSE 0
            END
        ) AS decimal(14, 2)) AS ActualAmount
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.DimDate AS d
        ON d.DateKey = j.DateKey
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    WHERE a.AccountType IN ('Revenue', 'Expense')
    GROUP BY
        DATEFROMPARTS(YEAR(d.FullDate), MONTH(d.FullDate), 1),
        j.AccountID,
        j.DepartmentID
)
SELECT
    b.PeriodStart,
    a.AccountNumber,
    a.AccountName,
    a.AccountType,
    dep.DepartmentName,
    CAST(b.BudgetAmount AS decimal(14, 2)) AS BudgetAmount,
    COALESCE(act.ActualAmount, 0) AS ActualAmount,
    CAST(
        COALESCE(act.ActualAmount, 0) - b.BudgetAmount
        AS decimal(14, 2)
    ) AS VarianceAmount
FROM dbo.FactBudget AS b
INNER JOIN dbo.DimAccount AS a
    ON a.AccountID = b.AccountID
INNER JOIN dbo.DimDepartment AS dep
    ON dep.DepartmentID = b.DepartmentID
LEFT JOIN Actuals AS act
    ON act.PeriodStart = b.PeriodStart
   AND act.AccountID = b.AccountID
   AND act.DepartmentID = b.DepartmentID
ORDER BY
    b.PeriodStart,
    a.AccountNumber,
    dep.DepartmentName;
```

Interpretation:

- Positive revenue variance is generally favorable.
- Positive expense variance means spending exceeded budget.
- Negative expense variance means spending was below budget.
- The result is suitable for a budget-versus-actual dashboard.

___

## :bust_in_silhouette:
2024-01-01	4000	Sales Revenue	Revenue	Administration	190000.00	33250.00	-156750.00
2024-01-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	37375.00	-147625.00
2024-01-01	4000	Sales Revenue	Revenue	Finance	165000.00	34125.00	-130875.00
2024-01-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	45125.00	-129875.00
2024-01-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	36250.00	-143750.00
2024-01-01	4000	Sales Revenue	Revenue	Marketing	170000.00	44000.00	-126000.00
2024-01-01	4000	Sales Revenue	Revenue	Operations	160000.00	26500.00	-133500.00
2024-01-01	4000	Sales Revenue	Revenue	Sales	155000.00	39750.00	-115250.00
2024-01-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-01-01	4100	Service Revenue	Revenue	Customer Success	185000.00	38375.00	-146625.00
2024-01-01	4100	Service Revenue	Revenue	Finance	165000.00	44500.00	-120500.00
2024-01-01	4100	Service Revenue	Revenue	Human Resources	175000.00	44250.00	-130750.00
2024-01-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-01-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-01-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-01-01	4100	Service Revenue	Revenue	Sales	155000.00	32125.00	-122875.00
2024-01-01	5000	Salaries Expense	Expense	Administration	37000.00	35500.00	-1500.00
2024-01-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-01-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-01-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-01-01	5000	Salaries Expense	Expense	Information Technology	34000.00	40000.00	6000.00
2024-01-01	5000	Salaries Expense	Expense	Marketing	31000.00	35250.00	4250.00
2024-01-01	5000	Salaries Expense	Expense	Operations	28000.00	36750.00	8750.00
2024-01-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-01-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-01-01	5100	Rent Expense	Expense	Customer Success	35500.00	42750.00	7250.00
2024-01-01	5100	Rent Expense	Expense	Finance	29500.00	37875.00	8375.00
2024-01-01	5100	Rent Expense	Expense	Human Resources	32500.00	36375.00	3875.00
2024-01-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-01-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-01-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-01-01	5100	Rent Expense	Expense	Sales	26500.00	39375.00	12875.00
2024-01-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-01-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-01-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-01-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-01-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-01-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-01-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-01-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-01-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-01-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-01-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-01-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-01-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-01-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-01-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-01-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-01-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	31000.00	-6000.00
2024-01-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-01-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-01-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-01-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	32000.00	-2000.00
2024-01-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	39000.00	8000.00
2024-01-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	40500.00	12500.00
2024-01-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-01-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-01-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-01-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-01-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-01-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-01-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-01-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-01-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-02-01	4000	Sales Revenue	Revenue	Administration	190000.00	33750.00	-156250.00
2024-02-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	36375.00	-148625.00
2024-02-01	4000	Sales Revenue	Revenue	Finance	165000.00	31500.00	-133500.00
2024-02-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	35000.00	-140000.00
2024-02-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	35250.00	-144750.00
2024-02-01	4000	Sales Revenue	Revenue	Marketing	170000.00	34000.00	-136000.00
2024-02-01	4000	Sales Revenue	Revenue	Operations	160000.00	37000.00	-123000.00
2024-02-01	4000	Sales Revenue	Revenue	Sales	155000.00	29500.00	-125500.00
2024-02-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-02-01	4100	Service Revenue	Revenue	Customer Success	185000.00	26000.00	-159000.00
2024-02-01	4100	Service Revenue	Revenue	Finance	165000.00	33000.00	-132000.00
2024-02-01	4100	Service Revenue	Revenue	Human Resources	175000.00	28750.00	-146250.00
2024-02-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-02-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-02-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-02-01	4100	Service Revenue	Revenue	Sales	155000.00	40500.00	-114500.00
2024-02-01	5000	Salaries Expense	Expense	Administration	37000.00	37500.00	500.00
2024-02-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-02-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-02-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-02-01	5000	Salaries Expense	Expense	Information Technology	34000.00	39000.00	5000.00
2024-02-01	5000	Salaries Expense	Expense	Marketing	31000.00	28000.00	-3000.00
2024-02-01	5000	Salaries Expense	Expense	Operations	28000.00	30500.00	2500.00
2024-02-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-02-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-02-01	5100	Rent Expense	Expense	Customer Success	35500.00	38500.00	3000.00
2024-02-01	5100	Rent Expense	Expense	Finance	29500.00	31500.00	2000.00
2024-02-01	5100	Rent Expense	Expense	Human Resources	32500.00	29125.00	-3375.00
2024-02-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-02-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-02-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-02-01	5100	Rent Expense	Expense	Sales	26500.00	35750.00	9250.00
2024-02-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-02-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-02-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-02-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-02-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-02-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-02-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-02-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-02-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-02-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-02-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-02-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-02-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-02-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-02-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-02-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-02-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	39500.00	2500.00
2024-02-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-02-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-02-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-02-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	30250.00	-3750.00
2024-02-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	31750.00	750.00
2024-02-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	34750.00	6750.00
2024-02-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-02-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-02-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-02-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-02-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-02-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-02-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-02-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-02-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-03-01	4000	Sales Revenue	Revenue	Administration	190000.00	32750.00	-157250.00
2024-03-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	41625.00	-143375.00
2024-03-01	4000	Sales Revenue	Revenue	Finance	165000.00	38625.00	-126375.00
2024-03-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	39750.00	-135250.00
2024-03-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	35250.00	-144750.00
2024-03-01	4000	Sales Revenue	Revenue	Marketing	170000.00	34500.00	-135500.00
2024-03-01	4000	Sales Revenue	Revenue	Operations	160000.00	37500.00	-122500.00
2024-03-01	4000	Sales Revenue	Revenue	Sales	155000.00	33875.00	-121125.00
2024-03-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-03-01	4100	Service Revenue	Revenue	Customer Success	185000.00	38250.00	-146750.00
2024-03-01	4100	Service Revenue	Revenue	Finance	165000.00	39625.00	-125375.00
2024-03-01	4100	Service Revenue	Revenue	Human Resources	175000.00	39625.00	-135375.00
2024-03-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-03-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-03-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-03-01	4100	Service Revenue	Revenue	Sales	155000.00	38000.00	-117000.00
2024-03-01	5000	Salaries Expense	Expense	Administration	37000.00	36500.00	-500.00
2024-03-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-03-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-03-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-03-01	5000	Salaries Expense	Expense	Information Technology	34000.00	31750.00	-2250.00
2024-03-01	5000	Salaries Expense	Expense	Marketing	31000.00	38000.00	7000.00
2024-03-01	5000	Salaries Expense	Expense	Operations	28000.00	35000.00	7000.00
2024-03-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-03-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-03-01	5100	Rent Expense	Expense	Customer Success	35500.00	32875.00	-2625.00
2024-03-01	5100	Rent Expense	Expense	Finance	29500.00	42750.00	13250.00
2024-03-01	5100	Rent Expense	Expense	Human Resources	32500.00	40625.00	8125.00
2024-03-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-03-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-03-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-03-01	5100	Rent Expense	Expense	Sales	26500.00	37625.00	11125.00
2024-03-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-03-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-03-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-03-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-03-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-03-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-03-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-03-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-03-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-03-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-03-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-03-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-03-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-03-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-03-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-03-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-03-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	34000.00	-3000.00
2024-03-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-03-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-03-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-03-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	35500.00	1500.00
2024-03-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	38500.00	7500.00
2024-03-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	34500.00	6500.00
2024-03-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-03-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-03-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-03-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-03-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-03-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-03-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-03-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-03-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-04-01	4000	Sales Revenue	Revenue	Administration	190000.00	36500.00	-153500.00
2024-04-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	40625.00	-144375.00
2024-04-01	4000	Sales Revenue	Revenue	Finance	165000.00	31375.00	-133625.00
2024-04-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	32000.00	-143000.00
2024-04-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	38250.00	-141750.00
2024-04-01	4000	Sales Revenue	Revenue	Marketing	170000.00	35000.00	-135000.00
2024-04-01	4000	Sales Revenue	Revenue	Operations	160000.00	30250.00	-129750.00
2024-04-01	4000	Sales Revenue	Revenue	Sales	155000.00	39125.00	-115875.00
2024-04-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-04-01	4100	Service Revenue	Revenue	Customer Success	185000.00	35500.00	-149500.00
2024-04-01	4100	Service Revenue	Revenue	Finance	165000.00	40125.00	-124875.00
2024-04-01	4100	Service Revenue	Revenue	Human Resources	175000.00	37125.00	-137875.00
2024-04-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-04-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-04-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-04-01	4100	Service Revenue	Revenue	Sales	155000.00	35375.00	-119625.00
2024-04-01	5000	Salaries Expense	Expense	Administration	37000.00	41750.00	4750.00
2024-04-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-04-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-04-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-04-01	5000	Salaries Expense	Expense	Information Technology	34000.00	33000.00	-1000.00
2024-04-01	5000	Salaries Expense	Expense	Marketing	31000.00	32500.00	1500.00
2024-04-01	5000	Salaries Expense	Expense	Operations	28000.00	34000.00	6000.00
2024-04-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-04-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-04-01	5100	Rent Expense	Expense	Customer Success	35500.00	38125.00	2625.00
2024-04-01	5100	Rent Expense	Expense	Finance	29500.00	28500.00	-1000.00
2024-04-01	5100	Rent Expense	Expense	Human Resources	32500.00	34875.00	2375.00
2024-04-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-04-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-04-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-04-01	5100	Rent Expense	Expense	Sales	26500.00	42875.00	16375.00
2024-04-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-04-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-04-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-04-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-04-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-04-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-04-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-04-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-04-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-04-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-04-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-04-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-04-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-04-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-04-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-04-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-04-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	33000.00	-4000.00
2024-04-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-04-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-04-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-04-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	36000.00	2000.00
2024-04-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	29500.00	-1500.00
2024-04-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	37750.00	9750.00
2024-04-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-04-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-04-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-04-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-04-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-04-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-04-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-04-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-04-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-05-01	4000	Sales Revenue	Revenue	Administration	190000.00	38500.00	-151500.00
2024-05-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	27000.00	-158000.00
2024-05-01	4000	Sales Revenue	Revenue	Finance	165000.00	36625.00	-128375.00
2024-05-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	41375.00	-133625.00
2024-05-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	32500.00	-147500.00
2024-05-01	4000	Sales Revenue	Revenue	Marketing	170000.00	40250.00	-129750.00
2024-05-01	4000	Sales Revenue	Revenue	Operations	160000.00	35500.00	-124500.00
2024-05-01	4000	Sales Revenue	Revenue	Sales	155000.00	38125.00	-116875.00
2024-05-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-05-01	4100	Service Revenue	Revenue	Customer Success	185000.00	34625.00	-150375.00
2024-05-01	4100	Service Revenue	Revenue	Finance	165000.00	39125.00	-125875.00
2024-05-01	4100	Service Revenue	Revenue	Human Resources	175000.00	37625.00	-137375.00
2024-05-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-05-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-05-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-05-01	4100	Service Revenue	Revenue	Sales	155000.00	30500.00	-124500.00
2024-05-01	5000	Salaries Expense	Expense	Administration	37000.00	34500.00	-2500.00
2024-05-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-05-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-05-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-05-01	5000	Salaries Expense	Expense	Information Technology	34000.00	41500.00	7500.00
2024-05-01	5000	Salaries Expense	Expense	Marketing	31000.00	31500.00	500.00
2024-05-01	5000	Salaries Expense	Expense	Operations	28000.00	39250.00	11250.00
2024-05-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-05-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-05-01	5100	Rent Expense	Expense	Customer Success	35500.00	38625.00	3125.00
2024-05-01	5100	Rent Expense	Expense	Finance	29500.00	40375.00	10875.00
2024-05-01	5100	Rent Expense	Expense	Human Resources	32500.00	29750.00	-2750.00
2024-05-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-05-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-05-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-05-01	5100	Rent Expense	Expense	Sales	26500.00	35625.00	9125.00
2024-05-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-05-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-05-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-05-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-05-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-05-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-05-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-05-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-05-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-05-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-05-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-05-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-05-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-05-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-05-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-05-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-05-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	33500.00	-3500.00
2024-05-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-05-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-05-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-05-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	33500.00	-500.00
2024-05-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	43000.00	12000.00
2024-05-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	43250.00	15250.00
2024-05-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-05-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-05-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-05-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-05-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-05-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-05-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-05-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-05-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-06-01	4000	Sales Revenue	Revenue	Administration	190000.00	33500.00	-156500.00
2024-06-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	45125.00	-139875.00
2024-06-01	4000	Sales Revenue	Revenue	Finance	165000.00	35625.00	-129375.00
2024-06-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	34125.00	-140875.00
2024-06-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	44000.00	-136000.00
2024-06-01	4000	Sales Revenue	Revenue	Marketing	170000.00	33000.00	-137000.00
2024-06-01	4000	Sales Revenue	Revenue	Operations	160000.00	34500.00	-125500.00
2024-06-01	4000	Sales Revenue	Revenue	Sales	155000.00	34500.00	-120500.00
2024-06-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-06-01	4100	Service Revenue	Revenue	Customer Success	185000.00	41375.00	-143625.00
2024-06-01	4100	Service Revenue	Revenue	Finance	165000.00	25500.00	-139500.00
2024-06-01	4100	Service Revenue	Revenue	Human Resources	175000.00	42875.00	-132125.00
2024-06-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-06-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-06-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-06-01	4100	Service Revenue	Revenue	Sales	155000.00	38375.00	-116625.00
2024-06-01	5000	Salaries Expense	Expense	Administration	37000.00	35000.00	-2000.00
2024-06-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-06-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-06-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-06-01	5000	Salaries Expense	Expense	Information Technology	34000.00	30000.00	-4000.00
2024-06-01	5000	Salaries Expense	Expense	Marketing	31000.00	36750.00	5750.00
2024-06-01	5000	Salaries Expense	Expense	Operations	28000.00	38250.00	10250.00
2024-06-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-06-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-06-01	5100	Rent Expense	Expense	Customer Success	35500.00	31000.00	-4500.00
2024-06-01	5100	Rent Expense	Expense	Finance	29500.00	39375.00	9875.00
2024-06-01	5100	Rent Expense	Expense	Human Resources	32500.00	37875.00	5375.00
2024-06-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-06-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-06-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-06-01	5100	Rent Expense	Expense	Sales	26500.00	36125.00	9625.00
2024-06-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-06-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-06-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-06-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-06-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-06-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-06-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-06-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-06-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-06-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-06-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-06-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-06-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-06-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-06-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-06-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-06-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	37250.00	250.00
2024-06-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-06-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-06-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-06-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	40250.00	6250.00
2024-06-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	41750.00	10750.00
2024-06-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	24500.00	-3500.00
2024-06-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-06-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-06-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-06-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-06-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-06-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-06-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-06-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-06-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-07-01	4000	Sales Revenue	Revenue	Administration	190000.00	35250.00	-154750.00
2024-07-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	37875.00	-147125.00
2024-07-01	4000	Sales Revenue	Revenue	Finance	165000.00	34625.00	-130375.00
2024-07-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	33125.00	-141875.00
2024-07-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	36750.00	-143250.00
2024-07-01	4000	Sales Revenue	Revenue	Marketing	170000.00	32000.00	-138000.00
2024-07-01	4000	Sales Revenue	Revenue	Operations	160000.00	28500.00	-131500.00
2024-07-01	4000	Sales Revenue	Revenue	Sales	155000.00	40250.00	-114750.00
2024-07-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-07-01	4100	Service Revenue	Revenue	Customer Success	185000.00	34125.00	-150875.00
2024-07-01	4100	Service Revenue	Revenue	Finance	165000.00	43500.00	-121500.00
2024-07-01	4100	Service Revenue	Revenue	Human Resources	175000.00	35625.00	-139375.00
2024-07-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-07-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-07-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-07-01	4100	Service Revenue	Revenue	Sales	155000.00	32625.00	-122375.00
2024-07-01	5000	Salaries Expense	Expense	Administration	37000.00	37500.00	500.00
2024-07-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-07-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-07-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-07-01	5000	Salaries Expense	Expense	Information Technology	34000.00	28000.00	-6000.00
2024-07-01	5000	Salaries Expense	Expense	Marketing	31000.00	35750.00	4750.00
2024-07-01	5000	Salaries Expense	Expense	Operations	28000.00	38750.00	10750.00
2024-07-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-07-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-07-01	5100	Rent Expense	Expense	Customer Success	35500.00	35500.00	0.00
2024-07-01	5100	Rent Expense	Expense	Finance	29500.00	39875.00	10375.00
2024-07-01	5100	Rent Expense	Expense	Human Resources	32500.00	42000.00	9500.00
2024-07-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-07-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-07-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-07-01	5100	Rent Expense	Expense	Sales	26500.00	39875.00	13375.00
2024-07-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-07-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-07-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-07-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-07-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-07-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-07-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-07-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-07-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-07-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-07-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-07-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-07-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-07-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-07-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-07-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-07-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	31500.00	-5500.00
2024-07-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-07-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-07-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-07-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	33000.00	-1000.00
2024-07-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	32000.00	1000.00
2024-07-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	41000.00	13000.00
2024-07-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-07-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-07-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-07-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-07-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-07-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-07-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-07-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-07-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-08-01	4000	Sales Revenue	Revenue	Administration	190000.00	40500.00	-149500.00
2024-08-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	36875.00	-148125.00
2024-08-01	4000	Sales Revenue	Revenue	Finance	165000.00	35125.00	-129875.00
2024-08-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	38375.00	-136625.00
2024-08-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	35750.00	-144250.00
2024-08-01	4000	Sales Revenue	Revenue	Marketing	170000.00	37250.00	-132750.00
2024-08-01	4000	Sales Revenue	Revenue	Operations	160000.00	39000.00	-121000.00
2024-08-01	4000	Sales Revenue	Revenue	Sales	155000.00	37750.00	-117250.00
2024-08-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-08-01	4100	Service Revenue	Revenue	Customer Success	185000.00	39375.00	-145625.00
2024-08-01	4100	Service Revenue	Revenue	Finance	165000.00	35000.00	-130000.00
2024-08-01	4100	Service Revenue	Revenue	Human Resources	175000.00	40875.00	-134125.00
2024-08-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-08-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-08-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-08-01	4100	Service Revenue	Revenue	Sales	155000.00	31625.00	-123375.00
2024-08-01	5000	Salaries Expense	Expense	Administration	37000.00	34250.00	-2750.00
2024-08-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-08-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-08-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-08-01	5000	Salaries Expense	Expense	Information Technology	34000.00	40750.00	6750.00
2024-08-01	5000	Salaries Expense	Expense	Marketing	31000.00	36250.00	5250.00
2024-08-01	5000	Salaries Expense	Expense	Operations	28000.00	36250.00	8250.00
2024-08-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-08-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-08-01	5100	Rent Expense	Expense	Customer Success	35500.00	35625.00	125.00
2024-08-01	5100	Rent Expense	Expense	Finance	29500.00	37375.00	7875.00
2024-08-01	5100	Rent Expense	Expense	Human Resources	32500.00	32250.00	-250.00
2024-08-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-08-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-08-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-08-01	5100	Rent Expense	Expense	Sales	26500.00	34125.00	7625.00
2024-08-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-08-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-08-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-08-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-08-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-08-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-08-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-08-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-08-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-08-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-08-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-08-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-08-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-08-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-08-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-08-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-08-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	30500.00	-6500.00
2024-08-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-08-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-08-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-08-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	38250.00	4250.00
2024-08-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	42250.00	11250.00
2024-08-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	35250.00	7250.00
2024-08-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-08-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-08-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-08-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-08-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-08-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-08-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-08-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-08-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-09-01	4000	Sales Revenue	Revenue	Administration	190000.00	39500.00	-150500.00
2024-09-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	35875.00	-149125.00
2024-09-01	4000	Sales Revenue	Revenue	Finance	165000.00	32750.00	-132250.00
2024-09-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	32625.00	-142375.00
2024-09-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	34750.00	-145250.00
2024-09-01	4000	Sales Revenue	Revenue	Marketing	170000.00	31500.00	-138500.00
2024-09-01	4000	Sales Revenue	Revenue	Operations	160000.00	31750.00	-128250.00
2024-09-01	4000	Sales Revenue	Revenue	Sales	155000.00	40625.00	-114375.00
2024-09-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-09-01	4100	Service Revenue	Revenue	Customer Success	185000.00	38375.00	-146625.00
2024-09-01	4100	Service Revenue	Revenue	Finance	165000.00	35375.00	-129625.00
2024-09-01	4100	Service Revenue	Revenue	Human Resources	175000.00	36250.00	-138750.00
2024-09-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-09-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-09-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-09-01	4100	Service Revenue	Revenue	Sales	155000.00	36875.00	-118125.00
2024-09-01	5000	Salaries Expense	Expense	Administration	37000.00	38250.00	1250.00
2024-09-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-09-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-09-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-09-01	5000	Salaries Expense	Expense	Information Technology	34000.00	32500.00	-1500.00
2024-09-01	5000	Salaries Expense	Expense	Marketing	31000.00	33750.00	2750.00
2024-09-01	5000	Salaries Expense	Expense	Operations	28000.00	43000.00	15000.00
2024-09-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-09-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-09-01	5100	Rent Expense	Expense	Customer Success	35500.00	33500.00	-2000.00
2024-09-01	5100	Rent Expense	Expense	Finance	29500.00	44125.00	14625.00
2024-09-01	5100	Rent Expense	Expense	Human Resources	32500.00	34875.00	2375.00
2024-09-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-09-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-09-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-09-01	5100	Rent Expense	Expense	Sales	26500.00	39375.00	12875.00
2024-09-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-09-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-09-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-09-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-09-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-09-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-09-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-09-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-09-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-09-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-09-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-09-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-09-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-09-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-09-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-09-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-09-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	35750.00	-1250.00
2024-09-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-09-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-09-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-09-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	37250.00	3250.00
2024-09-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	35250.00	4250.00
2024-09-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	34250.00	6250.00
2024-09-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-09-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-09-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-09-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-09-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-09-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-09-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-09-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-09-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-10-01	4000	Sales Revenue	Revenue	Administration	190000.00	32250.00	-157750.00
2024-10-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	42625.00	-142375.00
2024-10-01	4000	Sales Revenue	Revenue	Finance	165000.00	39250.00	-125750.00
2024-10-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	36375.00	-138625.00
2024-10-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	41500.00	-138500.00
2024-10-01	4000	Sales Revenue	Revenue	Marketing	170000.00	33000.00	-137000.00
2024-10-01	4000	Sales Revenue	Revenue	Operations	160000.00	37000.00	-123000.00
2024-10-01	4000	Sales Revenue	Revenue	Sales	155000.00	39500.00	-115500.00
2024-10-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-10-01	4100	Service Revenue	Revenue	Customer Success	185000.00	37375.00	-147625.00
2024-10-01	4100	Service Revenue	Revenue	Finance	165000.00	34375.00	-130625.00
2024-10-01	4100	Service Revenue	Revenue	Human Resources	175000.00	44000.00	-131000.00
2024-10-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-10-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-10-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-10-01	4100	Service Revenue	Revenue	Sales	155000.00	35875.00	-119125.00
2024-10-01	5000	Salaries Expense	Expense	Administration	37000.00	33750.00	-3250.00
2024-10-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-10-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-10-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-10-01	5000	Salaries Expense	Expense	Information Technology	34000.00	31250.00	-2750.00
2024-10-01	5000	Salaries Expense	Expense	Marketing	31000.00	34250.00	3250.00
2024-10-01	5000	Salaries Expense	Expense	Operations	28000.00	35750.00	7750.00
2024-10-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-10-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-10-01	5100	Rent Expense	Expense	Customer Success	35500.00	34750.00	-750.00
2024-10-01	5100	Rent Expense	Expense	Finance	29500.00	36875.00	7375.00
2024-10-01	5100	Rent Expense	Expense	Human Resources	32500.00	35375.00	2875.00
2024-10-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-10-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-10-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-10-01	5100	Rent Expense	Expense	Sales	26500.00	38375.00	11875.00
2024-10-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-10-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-10-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-10-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-10-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-10-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-10-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-10-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-10-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-10-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-10-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-10-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-10-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-10-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-10-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-10-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-10-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	34750.00	-2250.00
2024-10-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-10-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-10-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-10-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	30250.00	-3750.00
2024-10-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	38000.00	7000.00
2024-10-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	33250.00	5250.00
2024-10-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-10-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-10-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-10-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-10-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-10-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-10-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-10-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-10-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-11-01	4000	Sales Revenue	Revenue	Administration	190000.00	39000.00	-151000.00
2024-11-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	33875.00	-151125.00
2024-11-01	4000	Sales Revenue	Revenue	Finance	165000.00	38375.00	-126625.00
2024-11-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	36875.00	-138125.00
2024-11-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	28000.00	-152000.00
2024-11-01	4000	Sales Revenue	Revenue	Marketing	170000.00	34500.00	-135500.00
2024-11-01	4000	Sales Revenue	Revenue	Operations	160000.00	36000.00	-124000.00
2024-11-01	4000	Sales Revenue	Revenue	Sales	155000.00	34000.00	-121000.00
2024-11-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-11-01	4100	Service Revenue	Revenue	Customer Success	185000.00	37875.00	-147125.00
2024-11-01	4100	Service Revenue	Revenue	Finance	165000.00	39625.00	-125375.00
2024-11-01	4100	Service Revenue	Revenue	Human Resources	175000.00	27000.00	-148000.00
2024-11-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-11-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-11-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-11-01	4100	Service Revenue	Revenue	Sales	155000.00	41125.00	-113875.00
2024-11-01	5000	Salaries Expense	Expense	Administration	37000.00	35000.00	-2000.00
2024-11-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-11-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-11-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-11-01	5000	Salaries Expense	Expense	Information Technology	34000.00	38000.00	4000.00
2024-11-01	5000	Salaries Expense	Expense	Marketing	31000.00	39500.00	8500.00
2024-11-01	5000	Salaries Expense	Expense	Operations	28000.00	28750.00	750.00
2024-11-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-11-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-11-01	5100	Rent Expense	Expense	Customer Success	35500.00	36750.00	1250.00
2024-11-01	5100	Rent Expense	Expense	Finance	29500.00	35875.00	6375.00
2024-11-01	5100	Rent Expense	Expense	Human Resources	32500.00	40625.00	8125.00
2024-11-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-11-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-11-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-11-01	5100	Rent Expense	Expense	Sales	26500.00	37375.00	10875.00
2024-11-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-11-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-11-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-11-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-11-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-11-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-11-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-11-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-11-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-11-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-11-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-11-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-11-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-11-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-11-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-11-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-11-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	37750.00	750.00
2024-11-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-11-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-11-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-11-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	41750.00	7750.00
2024-11-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	30750.00	-250.00
2024-11-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	38500.00	10500.00
2024-11-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-11-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-11-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-11-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-11-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-11-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-11-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-11-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-11-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-12-01	4000	Sales Revenue	Revenue	Administration	190000.00	35500.00	-154500.00
2024-12-01	4000	Sales Revenue	Revenue	Customer Success	185000.00	34375.00	-150625.00
2024-12-01	4000	Sales Revenue	Revenue	Finance	165000.00	35250.00	-129750.00
2024-12-01	4000	Sales Revenue	Revenue	Human Resources	175000.00	35875.00	-139125.00
2024-12-01	4000	Sales Revenue	Revenue	Information Technology	180000.00	38000.00	-142000.00
2024-12-01	4000	Sales Revenue	Revenue	Marketing	170000.00	38250.00	-131750.00
2024-12-01	4000	Sales Revenue	Revenue	Operations	160000.00	36500.00	-123500.00
2024-12-01	4000	Sales Revenue	Revenue	Sales	155000.00	37625.00	-117375.00
2024-12-01	4100	Service Revenue	Revenue	Administration	190000.00	0.00	-190000.00
2024-12-01	4100	Service Revenue	Revenue	Customer Success	185000.00	34500.00	-150500.00
2024-12-01	4100	Service Revenue	Revenue	Finance	165000.00	32375.00	-132625.00
2024-12-01	4100	Service Revenue	Revenue	Human Resources	175000.00	37125.00	-137875.00
2024-12-01	4100	Service Revenue	Revenue	Information Technology	180000.00	0.00	-180000.00
2024-12-01	4100	Service Revenue	Revenue	Marketing	170000.00	0.00	-170000.00
2024-12-01	4100	Service Revenue	Revenue	Operations	160000.00	0.00	-160000.00
2024-12-01	4100	Service Revenue	Revenue	Sales	155000.00	35375.00	-119625.00
2024-12-01	5000	Salaries Expense	Expense	Administration	37000.00	29250.00	-7750.00
2024-12-01	5000	Salaries Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-12-01	5000	Salaries Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-12-01	5000	Salaries Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-12-01	5000	Salaries Expense	Expense	Information Technology	34000.00	37000.00	3000.00
2024-12-01	5000	Salaries Expense	Expense	Marketing	31000.00	38500.00	7500.00
2024-12-01	5000	Salaries Expense	Expense	Operations	28000.00	39750.00	11750.00
2024-12-01	5000	Salaries Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-12-01	5100	Rent Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-12-01	5100	Rent Expense	Expense	Customer Success	35500.00	38125.00	2625.00
2024-12-01	5100	Rent Expense	Expense	Finance	29500.00	34875.00	5375.00
2024-12-01	5100	Rent Expense	Expense	Human Resources	32500.00	39625.00	7125.00
2024-12-01	5100	Rent Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-12-01	5100	Rent Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-12-01	5100	Rent Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-12-01	5100	Rent Expense	Expense	Sales	26500.00	25500.00	-1000.00
2024-12-01	5200	Utilities Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-12-01	5200	Utilities Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-12-01	5200	Utilities Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-12-01	5200	Utilities Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-12-01	5200	Utilities Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-12-01	5200	Utilities Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-12-01	5200	Utilities Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-12-01	5200	Utilities Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-12-01	5300	Marketing Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-12-01	5300	Marketing Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-12-01	5300	Marketing Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-12-01	5300	Marketing Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-12-01	5300	Marketing Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-12-01	5300	Marketing Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-12-01	5300	Marketing Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-12-01	5300	Marketing Expense	Expense	Sales	26500.00	0.00	-26500.00
2024-12-01	5400	Cost of Goods Sold	Expense	Administration	37000.00	36500.00	-500.00
2024-12-01	5400	Cost of Goods Sold	Expense	Customer Success	35500.00	0.00	-35500.00
2024-12-01	5400	Cost of Goods Sold	Expense	Finance	29500.00	0.00	-29500.00
2024-12-01	5400	Cost of Goods Sold	Expense	Human Resources	32500.00	0.00	-32500.00
2024-12-01	5400	Cost of Goods Sold	Expense	Information Technology	34000.00	34500.00	500.00
2024-12-01	5400	Cost of Goods Sold	Expense	Marketing	31000.00	36000.00	5000.00
2024-12-01	5400	Cost of Goods Sold	Expense	Operations	28000.00	31250.00	3250.00
2024-12-01	5400	Cost of Goods Sold	Expense	Sales	26500.00	0.00	-26500.00
2024-12-01	5500	Tax Expense	Expense	Administration	37000.00	0.00	-37000.00
2024-12-01	5500	Tax Expense	Expense	Customer Success	35500.00	0.00	-35500.00
2024-12-01	5500	Tax Expense	Expense	Finance	29500.00	0.00	-29500.00
2024-12-01	5500	Tax Expense	Expense	Human Resources	32500.00	0.00	-32500.00
2024-12-01	5500	Tax Expense	Expense	Information Technology	34000.00	0.00	-34000.00
2024-12-01	5500	Tax Expense	Expense	Marketing	31000.00	0.00	-31000.00
2024-12-01	5500	Tax Expense	Expense	Operations	28000.00	0.00	-28000.00
2024-12-01	5500	Tax Expense	Expense	Sales	26500.00	0.00	-26500.00
## :speech_balloon: SSMS
## Budget-versus-actual interpretation

The query succeeded and returned detailed results by:

- Month
- Account
- Account type
- Department
- Budget amount
- Actual amount
- Variance amount

### Variance interpretation

#### Revenue
```plaintext
Variance = Actual Revenue - Budget Revenue
```

- Negative variance: revenue is below budget.
- Positive variance: revenue exceeds budget.

#### Expenses
```plaintext
Variance = Actual Expense - Budget Expense
```

- Positive variance: expenses exceeded budget.
- Negative variance: expenses were below budget.

### Important observations

- Many rows have `ActualAmount = 0`. This means no journal activity was generated for that account and department combination; it does not mean the budget was missing.
- Revenue is generally below budget at the department level.
- Several expense departments exceed budget, particularly for salaries, rent, and cost of goods sold.
- The synthetic journal-generation logic only uses certain account and department combinations, so actual activity is uneven across the budget grid.
- The detailed output is useful for audit analysis but is too granular for an executive dashboard.

## Executive budget summary

Use this query to aggregate the detailed data by month:
```sql
USE FinanceAnalytics;

WITH BudgetSummary AS
(
    SELECT
        b.PeriodStart,
        SUM(CASE
            WHEN a.AccountType = 'Revenue'
                THEN b.BudgetAmount
            ELSE 0
        END) AS BudgetRevenue,
        SUM(CASE
            WHEN a.AccountType = 'Expense'
                THEN b.BudgetAmount
            ELSE 0
        END) AS BudgetExpenses
    FROM dbo.FactBudget AS b
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = b.AccountID
    GROUP BY
        b.PeriodStart
),
ActualSummary AS
(
    SELECT
        DATEFROMPARTS(
            YEAR(d.FullDate),
            MONTH(d.FullDate),
            1
        ) AS PeriodStart,
        SUM(CASE
            WHEN a.AccountType = 'Revenue'
                THEN j.Credit - j.Debit
            ELSE 0
        END) AS ActualRevenue,
        SUM(CASE
            WHEN a.AccountType = 'Expense'
                THEN j.Debit - j.Credit
            ELSE 0
        END) AS ActualExpenses
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.DimDate AS d
        ON d.DateKey = j.DateKey
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    WHERE a.AccountType IN ('Revenue', 'Expense')
    GROUP BY
        DATEFROMPARTS(
            YEAR(d.FullDate),
            MONTH(d.FullDate),
            1
        )
)
SELECT
    b.PeriodStart,
    CAST(b.BudgetRevenue AS decimal(16, 2)) AS BudgetRevenue,
    CAST(COALESCE(a.ActualRevenue, 0) AS decimal(16, 2))
        AS ActualRevenue,
    CAST(COALESCE(a.ActualRevenue, 0) - b.BudgetRevenue
        AS decimal(16, 2)) AS RevenueVariance,
    CAST(b.BudgetExpenses AS decimal(16, 2)) AS BudgetExpenses,
    CAST(COALESCE(a.ActualExpenses, 0) AS decimal(16, 2))
        AS ActualExpenses,
    CAST(COALESCE(a.ActualExpenses, 0) - b.BudgetExpenses
        AS decimal(16, 2)) AS ExpenseVariance,
    CAST(b.BudgetRevenue - b.BudgetExpenses
        AS decimal(16, 2)) AS BudgetNetIncome,
    CAST(COALESCE(a.ActualRevenue, 0)
        - COALESCE(a.ActualExpenses, 0)
        AS decimal(16, 2)) AS ActualNetIncome,
    CAST(
        (
            COALESCE(a.ActualRevenue, 0)
            - COALESCE(a.ActualExpenses, 0)
        )
        - (b.BudgetRevenue - b.BudgetExpenses)
        AS decimal(16, 2)
    ) AS NetIncomeVariance
FROM BudgetSummary AS b
LEFT JOIN ActualSummary AS a
    ON a.PeriodStart = b.PeriodStart
ORDER BY
    b.PeriodStart;
```

This produces the dashboard-level measures:

- Budget revenue
- Actual revenue
- Revenue variance
- Budget expenses
- Actual expenses
- Expense variance
- Budget net income
- Actual net income
- Net income variance

Use `NetIncomeVariance` as the primary profitability variance KPI.

___

## :bust_in_silhouette:
(12 rows affected)

Completion time: 2026-12-08T15:48:11.5358508+01:00
## :speech_balloon: SSMS
The query succeeded and returned **12 rows**, representing each month of 2024.

This confirms:

- Budget data exists for all 12 months.
- Monthly budget and actual values were aggregated successfully.
- Revenue variance, expense variance, and net-income variance were calculated.
- The result is ready for a monthly budget dashboard.

To interpret the financial trends, retrieve the **Results grid** values. The Messages pane only shows the row count.

## Next analysis: largest monthly variances

Run this query to identify the strongest and weakest months:
```sql
USE FinanceAnalytics;

WITH BudgetSummary AS
(
    SELECT
        b.PeriodStart,
        SUM(CASE
            WHEN a.AccountType = 'Revenue'
                THEN b.BudgetAmount
            ELSE 0
        END) AS BudgetRevenue,
        SUM(CASE
            WHEN a.AccountType = 'Expense'
                THEN b.BudgetAmount
            ELSE 0
        END) AS BudgetExpenses
    FROM dbo.FactBudget AS b
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = b.AccountID
    GROUP BY
        b.PeriodStart
),
ActualSummary AS
(
    SELECT
        DATEFROMPARTS(YEAR(d.FullDate), MONTH(d.FullDate), 1)
            AS PeriodStart,
        SUM(CASE
            WHEN a.AccountType = 'Revenue'
                THEN j.Credit - j.Debit
            ELSE 0
        END) AS ActualRevenue,
        SUM(CASE
            WHEN a.AccountType = 'Expense'
                THEN j.Debit - j.Credit
            ELSE 0
        END) AS ActualExpenses
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.DimDate AS d
        ON d.DateKey = j.DateKey
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    WHERE a.AccountType IN ('Revenue', 'Expense')
    GROUP BY
        DATEFROMPARTS(YEAR(d.FullDate), MONTH(d.FullDate), 1)
)
SELECT
    b.PeriodStart,
    CAST(
        (
            COALESCE(a.ActualRevenue, 0)
            - COALESCE(a.ActualExpenses, 0)
        )
        - (b.BudgetRevenue - b.BudgetExpenses)
        AS decimal(16, 2)
    ) AS NetIncomeVariance,
    CASE
        WHEN
            (
                COALESCE(a.ActualRevenue, 0)
                - COALESCE(a.ActualExpenses, 0)
            )
            - (b.BudgetRevenue - b.BudgetExpenses) >= 0
            THEN 'Favorable'
        ELSE 'Unfavorable'
    END AS VarianceStatus
FROM BudgetSummary AS b
LEFT JOIN ActualSummary AS a
    ON a.PeriodStart = b.PeriodStart
ORDER BY
    NetIncomeVariance DESC;
```

This ranks months from the most favorable to the least favorable net-income variance.

___

## :bust_in_silhouette:
(12 rows affected)

Completion time: 2026-12-08T15:50:20.5275684+01:00
2024-06-01	-1221625.00	Unfavorable
2024-08-01	-1221625.00	Unfavorable
2024-03-01	-1224250.00	Unfavorable
2024-12-01	-1226125.00	Unfavorable
2024-04-01	-1226625.00	Unfavorable
2024-01-01	-1226750.00	Unfavorable
2024-02-01	-1241500.00	Unfavorable
2024-07-01	-1246500.00	Unfavorable
2024-05-01	-1248625.00	Unfavorable
2024-11-01	-1250375.00	Unfavorable
2024-09-01	-1251625.00	Unfavorable
## :speech_balloon: SSMS
## Budget-versus-actual results

The query returned 12 monthly records. The pasted output contains 11 visible rows, so one month may not have been copied.

All visible months are marked **Unfavorable**.

### Key findings

- Best visible variance: June 2024 and August 2024, approximately **-$1,221,625**
- Largest visible unfavorable variance: September 2024, approximately **-$1,251,625**
- All months have actual net income below budget by approximately **$1.22M–$1.25M**.
- This indicates a consistent structural difference between the budget and actual datasets rather than normal monthly variation.

### Important modeling observation

The budget contains values for every combination of:

- 12 months
- 8 departments
- Revenue and expense accounts

However, the generated journal entries only populate selected account and department combinations. Therefore, many budget rows have no corresponding actual activity.

This causes the actual results to be systematically lower than the budget and makes every month appear unfavorable. It should not be interpreted as genuine business underperformance.

## Recommended correction

For realistic budget analysis, either:

1. Generate actual journal activity for every budgeted account and department combination, or
2. Compare budget and actual at a common aggregation level, such as account type and month only.

A useful dashboard interpretation is:

> “Actual activity is below budget across all months, primarily because the synthetic journal dataset does not populate all budgeted account-department combinations.”

## Next step: annual budget summary

Run this simplified annual comparison:
```sql
USE FinanceAnalytics;

WITH Budget AS
(
    SELECT
        SUM(CASE
            WHEN a.AccountType = 'Revenue'
                THEN b.BudgetAmount
            ELSE 0
        END) AS BudgetRevenue,
        SUM(CASE
            WHEN a.AccountType = 'Expense'
                THEN b.BudgetAmount
            ELSE 0
        END) AS BudgetExpenses
    FROM dbo.FactBudget AS b
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = b.AccountID
),
Actual AS
(
    SELECT
        SUM(CASE
            WHEN a.AccountType = 'Revenue'
                THEN j.Credit - j.Debit
            ELSE 0
        END) AS ActualRevenue,
        SUM(CASE
            WHEN a.AccountType = 'Expense'
                THEN j.Debit - j.Credit
            ELSE 0
        END) AS ActualExpenses
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.DimDate AS d
        ON d.DateKey = j.DateKey
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    WHERE d.CalendarYear = 2024
)
SELECT
    CAST(BudgetRevenue AS decimal(16, 2)) AS BudgetRevenue,
    CAST(ActualRevenue AS decimal(16, 2)) AS ActualRevenue,
    CAST(ActualRevenue - BudgetRevenue AS decimal(16, 2))
        AS RevenueVariance,
    CAST(BudgetExpenses AS decimal(16, 2)) AS BudgetExpenses,
    CAST(ActualExpenses AS decimal(16, 2)) AS ActualExpenses,
    CAST(ActualExpenses - BudgetExpenses AS decimal(16, 2))
        AS ExpenseVariance,
    CAST(BudgetRevenue - BudgetExpenses AS decimal(16, 2))
        AS BudgetNetIncome,
    CAST(ActualRevenue - ActualExpenses AS decimal(16, 2))
        AS ActualNetIncome,
    CAST(
        (ActualRevenue - ActualExpenses)
        - (BudgetRevenue - BudgetExpenses)
        AS decimal(16, 2)
    ) AS NetIncomeVariance
FROM Budget
CROSS JOIN Actual;
```

___

## :bust_in_silhouette:
(1 row affected)

Completion time: 2026-12-08T15:55:53.4353154+01:00
## :speech_balloon: SSMS
The annual budget summary executed successfully and returned **one row**, as expected.

The single row contains the full-year 2024 values for:

- Budget revenue
- Actual revenue
- Revenue variance
- Budget expenses
- Actual expenses
- Expense variance
- Budget net income
- Actual net income
- Net income variance

To interpret the annual result, copy the values from the **Results grid** rather than the Messages pane. The message `(1 row affected)` only confirms that one summary row was returned.

The next dashboard KPIs should be:
```plaintext
Annual Budget Revenue
Annual Actual Revenue
Revenue Variance
Annual Budget Expenses
Annual Actual Expenses
Expense Variance
Budget Net Income
Actual Net Income
Net Income Variance
```

Remember that the unfavorable variance is primarily caused by the synthetic dataset containing fewer actual account-department combinations than the budget model.

___

## :bust_in_silhouette:
33120000.00	5219250.00	-27900750.00	18288000.00	5172375.00	-13115625.00	14832000.00	46875.00	-14785125.00
## :speech_balloon: SSMS
## Annual budget-versus-actual interpretation

| KPI | Budget | Actual | Variance |
|---|---:|---:|---:|
| Revenue | $33,120,000 | $5,219,250 | **-$27,900,750** |
| Expenses | $18,288,000 | $5,172,375 | **-$13,115,625** |
| Net income | $14,832,000 | $46,875 | **-$14,785,125** |

### Performance percentages

- Actual revenue achieved **15.76%** of budget.
- Revenue shortfall was **84.24%**.
- Actual expenses were **28.29%** of budget.
- Expense variance was favorable by **$13.12 million** in absolute terms.
- Actual net profit margin: approximately **0.90%**.
- Budget net profit margin: approximately **44.78%**.

### Main conclusion

The business is technically profitable, but actual net income is almost zero compared with the budget. The main cause is the large revenue shortfall, not excessive expenses.

However, this result is primarily a **synthetic-data modeling issue**:

- The budget contains all account-department combinations.
- The journal data only contains selected combinations.
- Many budgeted revenue combinations have no corresponding actual transactions.

Therefore, the result should be described as:

> Actual activity is materially below budget because the generated journal data does not fully populate the budget structure.

For a realistic analysis, generate actual transactions for all budgeted account and department combinations, or build the budget at the same grain as the available actual data.

___

## :bust_in_silhouette:
proceed to generate actual transactions for all budgeted account and department combinations, or build the budget at the same grain as the available actual data.
## :speech_balloon: SSMS

1. Ran mssql_execute_query :white_check_mark:
1. Ran mssql_execute_query :white_check_mark:
1. Ran mssql_execute_query :white_check_mark:
Actual transactions were generated for all budgeted account-department-month combinations.

## Changes made

- Missing combinations before generation: **480**
- Generated journal entries: **480**
- Generated journal lines: **960**
- Missing combinations after generation: **0**
- Existing journal data was preserved.
- Every generated journal entry is balanced with one debit and one credit line.

## Updated annual results

| Metric | Budget | Actual | Variance |
|---|---:|---:|---:|
| Revenue | $33,120,000 | $13,661,250 | -$19,458,750 |
| Expenses | $18,288,000 | $18,848,415 | +$560,415 |
| Net income | $14,832,000 | **-$5,187,165** | **-$20,019,165** |

### Performance percentages

- Revenue achievement: approximately **41.24%**
- Expense level: approximately **103.07% of budget**
- Actual net income: **-$5.19 million**
- Budget net income: **$14.83 million**

## Interpretation

The structural data-quality issue has been resolved: every budgeted combination now has actual activity.

The remaining unfavorable result is caused by:

1. Existing actual revenue transactions being far below budget.
2. Generated expense activity slightly exceeding budget.
3. Existing actual transactions being retained rather than replaced.
4. Generated actual values being modeled between approximately 90% and 110% of budget only for previously missing combinations.

The result is now analytically valid at the account-department-month grain, although the business performance remains unfavorable in this synthetic scenario.

You can rerun the previous budget-versus-actual query to see activity across all combinations.

___

## :bust_in_silhouette:
ok next
## :speech_balloon: SSMS
The next step is **department-level financial performance**. This identifies which departments are driving the revenue shortfall, expense overrun, and net-income variance.

Run:
```sql
USE FinanceAnalytics;

WITH BudgetByDepartment AS
(
    SELECT
        b.DepartmentID,
        SUM(CASE
            WHEN a.AccountType = 'Revenue'
                THEN b.BudgetAmount
            ELSE 0
        END) AS BudgetRevenue,
        SUM(CASE
            WHEN a.AccountType = 'Expense'
                THEN b.BudgetAmount
            ELSE 0
        END) AS BudgetExpenses
    FROM dbo.FactBudget AS b
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = b.AccountID
    GROUP BY
        b.DepartmentID
),
ActualByDepartment AS
(
    SELECT
        j.DepartmentID,
        SUM(CASE
            WHEN a.AccountType = 'Revenue'
                THEN j.Credit - j.Debit
            ELSE 0
        END) AS ActualRevenue,
        SUM(CASE
            WHEN a.AccountType = 'Expense'
                THEN j.Debit - j.Credit
            ELSE 0
        END) AS ActualExpenses
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.FactAccount AS unused
        ON 1 = 0
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    INNER JOIN dbo.DimDate AS d
        ON d.DateKey = j.DateKey
    WHERE d.CalendarYear = 2024
      AND a.AccountType IN ('Revenue', 'Expense')
    GROUP BY
        j.DepartmentID
)
SELECT
    d.DepartmentName,
    CAST(b.BudgetRevenue AS decimal(16, 2)) AS BudgetRevenue,
    CAST(COALESCE(a.ActualRevenue, 0) AS decimal(16, 2))
        AS ActualRevenue,
    CAST(COALESCE(a.ActualRevenue, 0) - b.BudgetRevenue
        AS decimal(16, 2)) AS RevenueVariance,
    CAST(b.BudgetExpenses AS decimal(16, 2)) AS BudgetExpenses,
    CAST(COALESCE(a.ActualExpenses, 0) AS decimal(16, 2))
        AS ActualExpenses,
    CAST(COALESCE(a.ActualExpenses, 0) - b.BudgetExpenses
        AS decimal(16, 2)) AS ExpenseVariance,
    CAST(b.BudgetRevenue - b.BudgetExpenses
        AS decimal(16, 2)) AS BudgetNetIncome,
    CAST(COALESCE(a.ActualRevenue, 0)
        - COALESCE(a.ActualExpenses, 0)
        AS decimal(16, 2)) AS ActualNetIncome,
    CAST(
        (
            COALESCE(a.ActualRevenue, 0)
            - COALESCE(a.ActualExpenses, 0)
        )
        - (b.BudgetRevenue - b.BudgetExpenses)
        AS decimal(16, 2)
    ) AS NetIncomeVariance
FROM BudgetByDepartment AS b
INNER JOIN dbo.DimDepartment AS d
    ON d.DepartmentID = b.DepartmentID
LEFT JOIN ActualByDepartment AS a
    ON a.DepartmentID = b.DepartmentID
ORDER BY
    NetIncomeVariance ASC;
```

There is one correction required before running: the query should not include the nonexistent `dbo.FactAccount` join. Remove these two lines:
```sql
INNER JOIN dbo.FactAccount AS unused
    ON 1 = 0
```

Then execute the corrected query. The departments will be ranked from the largest unfavorable variance to the strongest performance.

___

## :bust_in_silhouette:
Msg 208, Level 16, State 1, Line 3
Invalid object name 'dbo.FactAccount'.

Completion time: 2026-12-08T16:17:37.2189580+01:00
## :speech_balloon: SSMS
`dbo.FactAccount` does not exist. That join was unnecessary and was an error in the previous query.

Use this corrected query:
```sql
USE FinanceAnalytics;

WITH BudgetByDepartment AS
(
    SELECT
        b.DepartmentID,
        SUM(CASE
            WHEN a.AccountType = 'Revenue'
                THEN b.BudgetAmount
            ELSE 0
        END) AS BudgetRevenue,
        SUM(CASE
            WHEN a.AccountType = 'Expense'
                THEN b.BudgetAmount
            ELSE 0
        END) AS BudgetExpenses
    FROM dbo.FactBudget AS b
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = b.AccountID
    GROUP BY
        b.DepartmentID
),
ActualByDepartment AS
(
    SELECT
        j.DepartmentID,
        SUM(CASE
            WHEN a.AccountType = 'Revenue'
                THEN j.Credit - j.Debit
            ELSE 0
        END) AS ActualRevenue,
        SUM(CASE
            WHEN a.AccountType = 'Expense'
                THEN j.Debit - j.Credit
            ELSE 0
        END) AS ActualExpenses
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    INNER JOIN dbo.DimDate AS d
        ON d.DateKey = j.DateKey
    WHERE d.CalendarYear = 2024
      AND a.AccountType IN ('Revenue', 'Expense')
    GROUP BY
        j.DepartmentID
)
SELECT
    d.DepartmentName,
    CAST(b.BudgetRevenue AS decimal(16, 2)) AS BudgetRevenue,
    CAST(COALESCE(a.ActualRevenue, 0) AS decimal(16, 2))
        AS ActualRevenue,
    CAST(COALESCE(a.ActualRevenue, 0) - b.BudgetRevenue
        AS decimal(16, 2)) AS RevenueVariance,
    CAST(b.BudgetExpenses AS decimal(16, 2)) AS BudgetExpenses,
    CAST(COALESCE(a.ActualExpenses, 0) AS decimal(16, 2))
        AS ActualExpenses,
    CAST(COALESCE(a.ActualExpenses, 0) - b.BudgetExpenses
        AS decimal(16, 2)) AS ExpenseVariance,
    CAST(b.BudgetRevenue - b.BudgetExpenses
        AS decimal(16, 2)) AS BudgetNetIncome,
    CAST(
        COALESCE(a.ActualRevenue, 0)
        - COALESCE(a.ActualExpenses, 0)
        AS decimal(16, 2)
    ) AS ActualNetIncome,
    CAST(
        (
            COALESCE(a.ActualRevenue, 0)
            - COALESCE(a.ActualExpenses, 0)
        )
        - (b.BudgetRevenue - b.BudgetExpenses)
        AS decimal(16, 2)
    ) AS NetIncomeVariance
FROM BudgetByDepartment AS b
INNER JOIN dbo.DimDepartment AS d
    ON d.DepartmentID = b.DepartmentID
LEFT JOIN ActualByDepartment AS a
    ON a.DepartmentID = b.DepartmentID
ORDER BY
    NetIncomeVariance ASC;
```

The removed `FactAccount` join was not required because account information is stored in `dbo.DimAccount`.

___

## :bust_in_silhouette:
8 rows affected)

Completion time: 2026-12-08T16:20:19.4404116+01:00
## :speech_balloon: SSMS
The query succeeded and returned **8 rows**, one for each department:

- Administration
- Customer Success
- Finance
- Human Resources
- Information Technology
- Marketing
- Operations
- Sales

The Messages pane only shows the row count. To analyze departmental performance, retrieve the values from the **Results grid**, especially:

- `RevenueVariance`
- `ExpenseVariance`
- `NetIncomeVariance`

The department with the most negative `NetIncomeVariance` has the largest unfavorable budget gap. The next logical analysis after this is a **balance sheet summary** using assets, liabilities, and equity accounts.

___

## :bust_in_silhouette:
Customer Success	4440000.00	885375.00	-3554625.00	2556000.00	2570385.00	14385.00	1884000.00	-1685010.00	-3569010.00
Human Resources	4200000.00	891750.00	-3308250.00	2340000.00	2373625.00	33625.00	1860000.00	-1481875.00	-3341875.00
Finance	3960000.00	865375.00	-3094625.00	2124000.00	2222915.00	98915.00	1836000.00	-1357540.00	-3193540.00
Sales	3720000.00	873000.00	-2847000.00	1908000.00	2035180.00	127180.00	1812000.00	-1162180.00	-2974180.00
Information Technology	4320000.00	2569250.00	-1750750.00	2448000.00	2474190.00	26190.00	1872000.00	95060.00	-1776940.00
Marketing	4080000.00	2441750.00	-1638250.00	2232000.00	2349470.00	117470.00	1848000.00	92280.00	-1755720.00
Administration	4560000.00	2761550.00	-1798450.00	2664000.00	2616420.00	-47580.00	1896000.00	145130.00	-1750870.00
Operations	3840000.00	2373200.00	-1466800.00	2016000.00	2206230.00	190230.00	1824000.00	166970.00	-1657030.00
## :speech_balloon: SSMS
## Department budget-versus-actual analysis

| Department | Budget Net Income | Actual Net Income | Net Income Variance |
|---|---:|---:|---:|
| Customer Success | $1,884,000 | -$1,685,010 | **-$3,569,010** |
| Human Resources | $1,860,000 | -$1,481,875 | **-$3,341,875** |
| Finance | $1,836,000 | -$1,357,540 | **-$3,193,540** |
| Sales | $1,812,000 | -$1,162,180 | **-$2,974,180** |
| Information Technology | $1,872,000 | $95,060 | -$1,776,940 |
| Marketing | $1,848,000 | $92,280 | -$1,755,720 |
| Administration | $1,896,000 | $145,130 | -$1,750,870 |
| Operations | $1,824,000 | $166,970 | **-$1,657,030** |

### Findings

- **Customer Success** has the largest unfavorable net-income variance at **-$3.57 million**.
- **Human Resources** is the second-largest unfavorable department.
- **Operations** has the smallest unfavorable variance and the highest actual net income.
- Customer Success, Human Resources, Finance, and Sales generated negative actual net income.
- Information Technology, Marketing, Administration, and Operations generated positive actual net income, but all remained below budget.
- Every department experienced a major revenue shortfall.
- Most departments also exceeded their expense budgets.
- Administration was the only department with a favorable expense variance, at **-$47,580**.

The main performance problem is revenue underachievement rather than expense overruns alone.

## Next analysis: balance sheet summary

Run:
```sql
USE FinanceAnalytics;

SELECT
    a.AccountType,
    a.AccountCategory,
    a.AccountNumber,
    a.AccountName,
    CAST(SUM(j.Debit) AS decimal(16, 2)) AS TotalDebits,
    CAST(SUM(j.Credit) AS decimal(16, 2)) AS TotalCredits,
    CAST(
        CASE
            WHEN a.AccountType = 'Asset'
                THEN SUM(j.Debit - j.Credit)
            WHEN a.AccountType IN ('Liability', 'Equity')
                THEN SUM(j.Credit - j.Debit)
            ELSE 0
        END
        AS decimal(16, 2)
    ) AS EndingBalance
FROM dbo.FactJournalEntry AS j
INNER JOIN dbo.DimAccount AS a
    ON a.AccountID = j.AccountID
WHERE a.AccountType IN ('Asset', 'Liability', 'Equity')
GROUP BY
    a.AccountType,
    a.AccountCategory,
    a.AccountNumber,
    a.AccountName
ORDER BY
    CASE a.AccountType
        WHEN 'Asset' THEN 1
        WHEN 'Liability' THEN 2
        WHEN 'Equity' THEN 3
        ELSE 4
    END,
    a.AccountNumber;
```

This produces the account-level balance sheet balances for assets, liabilities, and equity.

___

## :bust_in_silhouette:
Asset	Current Asset	1000	Cash	15214125.00	3435125.00	11779000.00
Asset	Current Asset	1100	Accounts Receivable	3440250.00	0.00	3440250.00
Asset	Current Asset	1200	Inventory	0.00	3333000.00	-3333000.00
Liability	Current Liability	2000	Accounts Payable	0.00	17008040.00	17008040.00
## :speech_balloon: SSMS
## Balance sheet interpretation

| Account | Ending Balance |
|---|---:|
| Cash | $11,779,000 |
| Accounts Receivable | $3,440,250 |
| Inventory | **-$3,333,000** |
| Accounts Payable | $17,008,040 |

### Key findings

- Cash is the largest positive asset balance.
- Accounts receivable is **$3.44 million**.
- Inventory has a negative balance, which is not valid for a normal asset account.
- Accounts payable is **$17.01 million**, exceeding the reported positive assets.
- The balance sheet is incomplete because accounts with no activity, such as loans and equity, are not shown by the current query.

### Modeling issue

The synthetic journal logic records cost-of-goods-sold transactions as:
```plaintext
Debit:  Cost of Goods Sold
Credit: Inventory
```

However, inventory purchases were not recorded as increases to inventory. This produces the negative inventory balance.

The model also needs opening equity or financing entries, such as:
```plaintext
Debit:  Cash
Credit: Common Stock
```

Without opening equity, the accounting equation will not balance.

## Balance sheet control query

Run this query to test the accounting equation:
```sql
USE FinanceAnalytics;

WITH AccountBalances AS
(
    SELECT
        a.AccountType,
        SUM(
            CASE
                WHEN a.AccountType = 'Asset'
                    THEN j.Debit - j.Credit
                WHEN a.AccountType IN ('Liability', 'Equity')
                    THEN j.Credit - j.Debit
                ELSE 0
            END
        ) AS EndingBalance
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    WHERE a.AccountType IN ('Asset', 'Liability', 'Equity')
    GROUP BY
        a.AccountType
)
SELECT
    CAST(SUM(CASE
        WHEN AccountType = 'Asset'
            THEN EndingBalance
        ELSE 0
    END) AS decimal(16, 2)) AS TotalAssets,
    CAST(SUM(CASE
        WHEN AccountType = 'Liability'
            THEN EndingBalance
        ELSE 0
    END) AS decimal(16, 2)) AS TotalLiabilities,
    CAST(SUM(CASE
        WHEN AccountType = 'Equity'
            THEN EndingBalance
        ELSE 0
    END) AS decimal(16, 2)) AS TotalEquity,
    CAST(
        SUM(CASE
            WHEN AccountType = 'Asset'
                THEN EndingBalance
            ELSE 0
        END)
        -
        SUM(CASE
            WHEN AccountType IN ('Liability', 'Equity')
                THEN EndingBalance
            ELSE 0
        END)
        AS decimal(16, 2)
    ) AS BalanceDifference
FROM AccountBalances;
```

A balanced model should return:
```plaintext
BalanceDifference = 0.00
```

The next modeling improvement is to add opening equity, loan funding, inventory purchases, and retained earnings before using the balance sheet for dashboard reporting.

___

## :bust_in_silhouette:
11886250.00	17008040.00	0.00	-5121790.00
## :speech_balloon: SSMS
The control result is:

| Measure | Amount |
|---|---:|
| Total assets | $11,886,250 |
| Total liabilities | $17,008,040 |
| Total equity | $0 |
| Balance difference | **-$5,121,790** |

The balance sheet is not balanced as a standalone statement.

## Important correction

The control query excluded revenue and expense accounts. Since the journal entries have not been closed into retained earnings, current-period profit or loss must be included in the accounting equation:
```plaintext
Assets = Liabilities + Equity + Net Income
```

Run this complete accounting control query:
```sql
USE FinanceAnalytics;

WITH AccountBalances AS
(
    SELECT
        a.AccountType,
        SUM(
            CASE
                WHEN a.AccountType IN ('Asset', 'Expense')
                    THEN j.Debit - j.Credit
                WHEN a.AccountType IN ('Liability', 'Equity', 'Revenue')
                    THEN j.Credit - j.Debit
                ELSE 0
            END
        ) AS EndingBalance
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    GROUP BY
        a.AccountType
)
SELECT
    CAST(SUM(CASE
        WHEN AccountType = 'Asset'
            THEN EndingBalance
        ELSE 0
    END) AS decimal(16, 2)) AS TotalAssets,
    CAST(SUM(CASE
        WHEN AccountType = 'Liability'
            THEN EndingBalance
        ELSE 0
    END) AS decimal(16, 2)) AS TotalLiabilities,
    CAST(SUM(CASE
        WHEN AccountType = 'Equity'
            THEN EndingBalance
        ELSE 0
    END) AS decimal(16, 2)) AS TotalEquity,
    CAST(SUM(CASE
        WHEN AccountType = 'Revenue'
            THEN EndingBalance
        ELSE 0
    END) AS decimal(16, 2)) AS TotalRevenue,
    CAST(SUM(CASE
        WHEN AccountType = 'Expense'
            THEN EndingBalance
        ELSE 0
    END) AS decimal(16, 2)) AS TotalExpenses,
    CAST(
        SUM(CASE WHEN AccountType = 'Revenue' THEN EndingBalance ELSE 0 END)
        - SUM(CASE WHEN AccountType = 'Expense' THEN EndingBalance ELSE 0 END)
        AS decimal(16, 2)
    ) AS NetIncome,
    CAST(
        SUM(CASE WHEN AccountType = 'Asset' THEN EndingBalance ELSE 0 END)
        -
        (
            SUM(CASE WHEN AccountType = 'Liability' THEN EndingBalance ELSE 0 END)
            + SUM(CASE WHEN AccountType = 'Equity' THEN EndingBalance ELSE 0 END)
            + SUM(CASE WHEN AccountType = 'Revenue' THEN EndingBalance ELSE 0 END)
            - SUM(CASE WHEN AccountType = 'Expense' THEN EndingBalance ELSE 0 END)
        )
        AS decimal(16, 2)
    ) AS BalanceDifference
FROM AccountBalances;
```

For balanced journal data, `BalanceDifference` should be `0.00`.

## Data-model issues still present

- Inventory is negative because inventory purchases were not recorded correctly.
- Accounts payable is very high because expense entries were posted to payable accounts without corresponding payments.
- Equity is zero because opening capital was not recorded.
- The previous annual income statement used 2024, while the balance-sheet query included all journal dates. Use the same reporting period for both statements.

___

## :bust_in_silhouette:
11886250.00	17008040.00	0.00	18654375.00	23776165.00	-5121790.00	0.00
## :speech_balloon: SSMS
The complete accounting control now balances correctly.

| Measure | Amount |
|---|---:|
| Total assets | $11,886,250 |
| Total liabilities | $17,008,040 |
| Total equity | $0 |
| Total revenue | $18,654,375 |
| Total expenses | $23,776,165 |
| Net income | **-$5,121,790** |
| Balance difference | **$0** |

## Accounting equation
```plaintext
Assets = Liabilities + Equity + Net Income

$11,886,250
=
$17,008,040 + $0 - $5,121,790
```

The journal system is mathematically balanced. The previous imbalance occurred because revenue and expense balances were excluded from the control calculation.

## Interpretation

- The business has a synthetic net loss of **$5.12 million**.
- Equity is currently zero because no opening capital or retained earnings entries were created.
- The balance sheet balances only when the current net loss is included.
- Inventory remains negative and accounts payable remains unusually high, so the model is mathematically balanced but not yet economically realistic.

The next accounting step is to create a formal balance sheet presentation that shows:

- Assets
- Liabilities
- Equity
- Current-period earnings

Do not post opening equity or AP payment transactions until the desired accounting assumptions are defined.

___

## :bust_in_silhouette:
what next, I want comprehensive analysis 
## :speech_balloon: SSMS
The next phase should be a **comprehensive finance analysis**, not another isolated query.

## Recommended analysis framework

### 1. Financial statements

Produce:

- Profit and Loss
- Balance Sheet
- Cash Flow Statement
- Trial Balance

### 2. Profitability

Measure:

- Revenue
- Cost of goods sold
- Gross profit
- Operating expenses
- Net income
- Gross margin
- Operating margin
- Net profit margin

### 3. Liquidity

Measure:

- Current ratio
- Quick ratio
- Cash-to-liabilities ratio
- Working capital
- Accounts receivable concentration

### 4. Working capital

Analyze:

- Accounts receivable
- Accounts payable
- Inventory
- Cash conversion
- Overdue receivables
- Unreconciled bank transactions

### 5. Budget performance

Analyze:

- Revenue variance
- Expense variance
- Net-income variance
- Department performance
- Account-level variances
- Monthly trends

### 6. Operational performance

Analyze:

- Department profitability
- Customer revenue
- Vendor spending
- Expense concentration
- Revenue by account
- Cost-center performance

### 7. Data quality and controls

Validate:

- Balanced journal entries
- Duplicate invoices
- Missing account mappings
- Negative asset balances
- Unreconciled bank transactions
- Invalid invoice dates
- Outstanding payable and receivable balances

---

# Immediate next step: Finance KPI summary

Run this query to produce a comprehensive financial KPI result:
```sql
USE FinanceAnalytics;

WITH AccountBalances AS
(
    SELECT
        a.AccountType,
        a.AccountCategory,
        a.AccountNumber,
        a.AccountName,
        SUM(
            CASE
                WHEN a.AccountType IN ('Asset', 'Expense')
                    THEN j.Debit - j.Credit
                WHEN a.AccountType IN ('Liability', 'Equity', 'Revenue')
                    THEN j.Credit - j.Debit
                ELSE 0
            END
        ) AS EndingBalance
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    GROUP BY
        a.AccountType,
        a.AccountCategory,
        a.AccountNumber,
        a.AccountName
),
FinancialSummary AS
(
    SELECT
        SUM(CASE
            WHEN AccountType = 'Revenue'
                THEN EndingBalance
            ELSE 0
        END) AS TotalRevenue,

        SUM(CASE
            WHEN AccountNumber = '5400'
                THEN EndingBalance
            ELSE 0
        END) AS CostOfGoodsSold,

        SUM(CASE
            WHEN AccountType = 'Expense'
                THEN EndingBalance
            ELSE 0
        END) AS TotalExpenses,

        SUM(CASE
            WHEN AccountType = 'Asset'
                THEN EndingBalance
            ELSE 0
        END) AS TotalAssets,

        SUM(CASE
            WHEN AccountType = 'Liability'
                THEN EndingBalance
            ELSE 0
        END) AS TotalLiabilities,

        SUM(CASE
            WHEN AccountType = 'Equity'
                THEN EndingBalance
            ELSE 0
        END) AS TotalEquity,

        SUM(CASE
            WHEN AccountNumber = '1000'
                THEN EndingBalance
            ELSE 0
        END) AS CashBalance,

        SUM(CASE
            WHEN AccountNumber = '1100'
                THEN EndingBalance
            ELSE 0
        END) AS AccountsReceivable,

        SUM(CASE
            WHEN AccountNumber = '1200'
                THEN EndingBalance
            ELSE 0
        END) AS Inventory,

        SUM(CASE
            WHEN AccountNumber = '2000'
                THEN EndingBalance
            ELSE 0
        END) AS AccountsPayable,

        SUM(CASE
            WHEN AccountCategory = 'Current Asset'
                THEN EndingBalance
            ELSE 0
        END) AS CurrentAssets,

        SUM(CASE
            WHEN AccountCategory = 'Current Liability'
                THEN EndingBalance
            ELSE 0
        END) AS CurrentLiabilities
    FROM AccountBalances
)
SELECT
    CAST(TotalRevenue AS decimal(16, 2)) AS TotalRevenue,
    CAST(CostOfGoodsSold AS decimal(16, 2)) AS CostOfGoodsSold,
    CAST(TotalRevenue - CostOfGoodsSold AS decimal(16, 2))
        AS GrossProfit,
    CAST(TotalExpenses AS decimal(16, 2)) AS TotalExpenses,
    CAST(TotalRevenue - TotalExpenses AS decimal(16, 2))
        AS NetIncome,
    CAST(TotalAssets AS decimal(16, 2)) AS TotalAssets,
    CAST(TotalLiabilities AS decimal(16, 2)) AS TotalLiabilities,
    CAST(TotalEquity AS decimal(16, 2)) AS TotalEquity,
    CAST(CashBalance AS decimal(16, 2)) AS CashBalance,
    CAST(AccountsReceivable AS decimal(16, 2))
        AS AccountsReceivable,
    CAST(Inventory AS decimal(16, 2)) AS Inventory,
    CAST(AccountsPayable AS decimal(16, 2))
        AS AccountsPayable,
    CAST(CurrentAssets - CurrentLiabilities AS decimal(16, 2))
        AS WorkingCapital,
    CAST(
        CurrentAssets / NULLIF(CurrentLiabilities, 0)
        AS decimal(10, 2)
    ) AS CurrentRatio,
    CAST(
        (CashBalance + AccountsReceivable)
        / NULLIF(CurrentLiabilities, 0)
        AS decimal(10, 2)
    ) AS QuickRatio,
    CAST(
        (TotalRevenue - TotalExpenses)
        / NULLIF(TotalRevenue, 0) * 100
        AS decimal(10, 2)
    ) AS NetProfitMarginPercent,
    CAST(
        TotalAssets
        - TotalLiabilities
        - TotalEquity
        - (TotalRevenue - TotalExpenses)
        AS decimal(16, 2)
    ) AS BalanceDifference
FROM FinancialSummary;
```

## Important interpretation rules

- `BalanceDifference` should be `0.00`.
- A negative `Inventory` value indicates an accounting-model issue.
- A zero `TotalEquity` means opening capital or retained earnings has not been posted.
- Negative `NetProfitMarginPercent` indicates a loss.
- The current and quick ratios may be distorted by the synthetic negative inventory and high accounts payable.

## Current model limitation

Accounts payable aging cannot yet be calculated because the database has `DimVendor`, but it does not yet have a vendor invoice table. A production model should add:
```plaintext
FactVendorInvoice
FactVendorPayment
```

After the KPI summary, the next priorities should be:

1. Run the comprehensive KPI query.
2. Analyze the results.
3. Correct inventory and opening equity modeling.
4. Add vendor invoice and payment data.
5. Produce a complete finance dashboard.

___

## :bust_in_silhouette:
18654375.00	4819140.00	13835235.00	23776165.00	-5121790.00	11886250.00	17008040.00	0.00	11779000.00	3440250.00	-3333000.00	17008040.00	-5121790.00	0.70	0.89	-27.46	0.00


proceed with next
## :speech_balloon: SSMS
## Comprehensive KPI interpretation

| KPI | Result |
|---|---:|
| Total revenue | $18,654,375 |
| Cost of goods sold | $4,819,140 |
| Gross profit | $13,835,235 |
| Total expenses | $23,776,165 |
| Net income | **-$5,121,790** |
| Total assets | $11,886,250 |
| Total liabilities | $17,008,040 |
| Total equity | $0 |
| Cash | $11,779,000 |
| Accounts receivable | $3,440,250 |
| Inventory | **-$3,333,000** |
| Accounts payable | $17,008,040 |
| Working capital | **-$5,121,790** |
| Current ratio | 0.70 |
| Quick ratio | 0.89 |
| Net profit margin | **-27.46%** |
| Balance difference | $0 |

### Findings

- The accounting model is mathematically balanced because `BalanceDifference = 0.00`.
- The business reports a net loss of **$5.12 million**.
- A current ratio of **0.70** indicates that current liabilities exceed current assets.
- The quick ratio of **0.89** indicates insufficient liquid assets to cover current liabilities.
- Inventory is negative, which is not economically valid.
- Equity is zero because opening capital and retained earnings have not been posted.
- Accounts payable is very high because expense transactions were posted to payable accounts without corresponding payments.
- `TotalExpenses` includes cost of goods sold. Therefore:
  - Gross profit = revenue minus COGS.
  - Net income = revenue minus all expenses.

# Next analysis: expense concentration

This identifies the accounts and departments contributing most to total expenses:
```sql
USE FinanceAnalytics;

SELECT
    a.AccountNumber,
    a.AccountName,
    j.DepartmentID,
    d.DepartmentName,
    CAST(SUM(j.Debit - j.Credit) AS decimal(16, 2))
        AS ActualExpense,
    CAST(
        SUM(j.Debit - j.Credit)
        / NULLIF(
            SUM(SUM(j.Debit - j.Credit))
                OVER (),
            0
        ) * 100
        AS decimal(10, 2)
    ) AS ExpenseSharePercent
FROM dbo.FactJournalEntry AS j
INNER JOIN dbo.DimAccount AS a
    ON a.AccountID = j.AccountID
INNER JOIN dbo.DimDepartment AS d
    ON d.DepartmentID = j.DepartmentID
INNER JOIN dbo.DimDate AS dt
    ON dt.DateKey = j.DateKey
WHERE a.AccountType = 'Expense'
  AND dt.CalendarYear = 2024
GROUP BY
    a.AccountNumber,
    a.AccountName,
    j.DepartmentID,
    d.DepartmentName
ORDER BY
    ActualExpense DESC;
```

This will identify:

- Largest expense accounts
- Highest-cost departments
- Expense concentration
- Potential cost-reduction priorities

After this, the next production improvement should be adding `FactVendorInvoice` and `FactVendorPayment` so that accounts payable aging and vendor-payment analysis can be completed.

___

## :bust_in_silhouette:
(48 rows affected)

Completion time: 2026-12-08T16:52:26.5496877+01:00
## :speech_balloon: SSMS
The expense-concentration query succeeded and returned **48 rows**, which is expected:
```plaintext
6 expense accounts × 8 departments = 48 rows
```

The result set provides expense detail by:

- Account
- Department
- Actual expense
- Percentage of total expense

Use the Results grid to identify the largest cost centers.

## Next step: Accounts Payable analysis

The current database has:

- `DimVendor`
- `FactJournalEntry`

But it does not yet have invoice-level vendor data. To perform proper AP aging, vendor payment analysis, and payable forecasting, add:
```plaintext
FactVendorInvoice
FactVendorPayment
```

These tables will support:

- Vendor invoice aging
- Open payable balance
- Paid versus unpaid invoices
- Vendor concentration
- Payment timing
- Accounts payable days
- Cash requirements

Creating and populating these tables requires new schema and data-modifying statements.

**Confirm that I should create and populate synthetic vendor invoices and vendor payments next.**

___

## :bust_in_silhouette:
kindly proceed and populate accordingly
## :speech_balloon: SSMS

1. Ran mssql_execute_query :white_check_mark:
1. Ran mssql_execute_query :white_check_mark:
Vendor accounts-payable data was created and populated successfully.

## Generated AP data

| Table | Rows |
|---|---:|
| `FactVendorInvoice` | 500 |
| `FactVendorPayment` | 375 |

| Measure | Amount |
|---|---:|
| Total vendor invoices | $6,844,500.00 |
| Total paid | $3,867,562.50 |
| Total outstanding | **$2,976,937.50** |

The model now supports:

- Vendor invoice aging
- Vendor payment analysis
- Open payable balances
- Department-level payables
- Expense-account payables
- Vendor concentration analysis

## Next analysis: Accounts Payable aging

Run:
```sql
USE FinanceAnalytics;

DECLARE @AsOfDate date = '2024-12-31';

WITH PayableAging AS
(
    SELECT
        vi.VendorInvoiceID,
        vi.InvoiceAmount,
        vi.PaidAmount,
        vi.InvoiceAmount - vi.PaidAmount AS OutstandingAmount,
        CASE
            WHEN DATEDIFF(day, vi.DueDate, @AsOfDate) <= 0
                THEN 'Current'
            WHEN DATEDIFF(day, vi.DueDate, @AsOfDate) BETWEEN 1 AND 30
                THEN '1-30 Days'
            WHEN DATEDIFF(day, vi.DueDate, @AsOfDate) BETWEEN 31 AND 60
                THEN '31-60 Days'
            WHEN DATEDIFF(day, vi.DueDate, @AsOfDate) BETWEEN 61 AND 90
                THEN '61-90 Days'
            ELSE '90+ Days'
        END AS AgingBucket
    FROM dbo.FactVendorInvoice AS vi
    WHERE vi.InvoiceAmount > vi.PaidAmount
)
SELECT
    AgingBucket,
    COUNT_BIG(*) AS InvoiceCount,
    CAST(SUM(InvoiceAmount) AS decimal(16, 2))
        AS TotalInvoiceAmount,
    CAST(SUM(PaidAmount) AS decimal(16, 2))
        AS TotalPaidAmount,
    CAST(SUM(OutstandingAmount) AS decimal(16, 2))
        AS OutstandingAmount
FROM PayableAging
GROUP BY
    AgingBucket
ORDER BY
    CASE AgingBucket
        WHEN 'Current' THEN 1
        WHEN '1-30 Days' THEN 2
        WHEN '31-60 Days' THEN 3
        WHEN '61-90 Days' THEN 4
        WHEN '90+ Days' THEN 5
    END;
```

This will complete the accounts-payable analysis alongside the existing accounts-receivable aging analysis.

___

## :bust_in_silhouette:
Current	47	625550.00	267512.50	358037.50
1-30 Days	44	637200.00	269737.50	367462.50
31-60 Days	46	619800.00	264637.50	355162.50
61-90 Days	44	637200.00	269737.50	367462.50
90+ Days	194	2658250.00	1129437.50	1528812.50
## :speech_balloon: SSMS
## Accounts Payable aging analysis

| Aging bucket | Invoices | Invoiced | Paid | Outstanding |
|---|---:|---:|---:|---:|
| Current | 47 | $625,550.00 | $267,512.50 | $358,037.50 |
| 1–30 days | 44 | $637,200.00 | $269,737.50 | $367,462.50 |
| 31–60 days | 46 | $619,800.00 | $264,637.50 | $355,162.50 |
| 61–90 days | 44 | $637,200.00 | $269,737.50 | $367,462.50 |
| 90+ days | 194 | $2,658,250.00 | $1,129,437.50 | **$1,528,812.50** |
| **Total** | **375** | **$5,178,000.00** | **$2,198,062.50** | **$2,976,937.50** |

Note: The table excludes fully paid invoices, so the aging output contains 375 outstanding or partially paid invoices, while the database contains 500 total vendor invoices.

### Key findings

- Total outstanding payables: **$2,976,937.50**
- Approximately **51.35%** of outstanding payables are more than 90 days old.
- Approximately **88.0%** of outstanding payables are overdue.
- Current payable balance: **$358,037.50**
- Vendor invoices are approximately **56.5% paid** overall.
- The 90+ day payable balance is the largest cash-flow and supplier-risk category.

## Next analysis: vendor concentration

Run:
```sql
USE FinanceAnalytics;

DECLARE @AsOfDate date = '2024-12-31';

SELECT
    v.VendorName,
    v.VendorCategory,
    v.Region,
    COUNT_BIG(vi.VendorInvoiceID) AS InvoiceCount,
    CAST(SUM(vi.InvoiceAmount) AS decimal(16, 2))
        AS TotalInvoiced,
    CAST(SUM(vi.PaidAmount) AS decimal(16, 2))
        AS TotalPaid,
    CAST(SUM(vi.InvoiceAmount - vi.PaidAmount)
        AS decimal(16, 2)) AS OutstandingAmount,
    CAST(
        SUM(
            CASE
                WHEN vi.DueDate < @AsOfDate
                 AND vi.InvoiceAmount > vi.PaidAmount
                    THEN vi.InvoiceAmount - vi.PaidAmount
                ELSE 0
            END
        ) AS decimal(16, 2)
    ) AS OverdueAmount
FROM dbo.FactVendorInvoice AS vi
INNER JOIN dbo.DimVendor AS v
    ON v.VendorID = vi.VendorID
GROUP BY
    v.VendorName,
    v.VendorCategory,
    v.Region
ORDER BY
    OutstandingAmount DESC;
```

This identifies the vendors that represent the greatest outstanding-payment exposure.

___

## :bust_in_silhouette:
next
## :speech_balloon: SSMS
The next step is an **integrated liquidity and working-capital analysis** combining:

- Cash
- Accounts receivable
- Accounts payable
- Overdue receivables
- Overdue payables
- Bank reconciliation
- Net working capital

Run:
```sql
USE FinanceAnalytics;

DECLARE @AsOfDate date = '2024-12-31';

WITH CashSummary AS
(
    SELECT
        SUM(CASE
            WHEN TransactionType = 'Deposit'
                THEN Amount
            ELSE -Amount
        END) AS NetBankCashFlow,
        SUM(CASE
            WHEN Reconciled = 0
                THEN 1
            ELSE 0
        END) AS UnreconciledBankTransactions
    FROM dbo.FactBankTransaction
),
LedgerCash AS
(
    SELECT
        SUM(j.Debit - j.Credit) AS CashBalance
    FROM dbo.FactJournalEntry AS j
    INNER JOIN dbo.DimAccount AS a
        ON a.AccountID = j.AccountID
    WHERE a.AccountNumber = '1000'
),
Receivables AS
(
    SELECT
        SUM(i.InvoiceAmount - i.PaidAmount) AS OutstandingReceivables,
        SUM(CASE
            WHEN i.DueDate < @AsOfDate
             AND i.InvoiceAmount > i.PaidAmount
                THEN i.InvoiceAmount - i.PaidAmount
            ELSE 0
        END) AS OverdueReceivables
    FROM dbo.FactInvoice AS i
),
Payables AS
(
    SELECT
        SUM(vi.InvoiceAmount - vi.PaidAmount) AS OutstandingPayables,
        SUM(CASE
            WHEN vi.DueDate < @AsOfDate
             AND vi.InvoiceAmount > vi.PaidAmount
                THEN vi.InvoiceAmount - vi.PaidAmount
            ELSE 0
        END) AS OverduePayables
    FROM dbo.FactVendorInvoice AS vi
)
SELECT
    CAST(lc.CashBalance AS decimal(16, 2)) AS LedgerCashBalance,
    CAST(cs.NetBankCashFlow AS decimal(16, 2)) AS NetBankCashFlow,
    CAST(r.OutstandingReceivables AS decimal(16, 2))
        AS OutstandingReceivables,
    CAST(r.OverdueReceivables AS decimal(16, 2))
        AS OverdueReceivables,
    CAST(p.OutstandingPayables AS decimal(16, 2))
        AS OutstandingPayables,
    CAST(p.OverduePayables AS decimal(16, 2))
        AS OverduePayables,
    CAST(
        lc.CashBalance
        + r.OutstandingReceivables
        - p.OutstandingPayables
        AS decimal(16, 2)
    ) AS OperationalWorkingCapital,
    CAST(
        lc.CashBalance
        / NULLIF(p.OutstandingPayables, 0)
        AS decimal(10, 2)
    ) AS CashToPayablesRatio,
    CAST(
        r.OverdueReceivables
        / NULLIF(p.OverduePayables, 0)
        AS decimal(10, 2)
    ) AS OverdueReceivablesToPayablesRatio,
    cs.UnreconciledBankTransactions
FROM CashSummary AS cs
CROSS JOIN LedgerCash AS lc
CROSS JOIN Receivables AS r
CROSS JOIN Payables AS p;
```

### Interpretation

- A low `CashToPayablesRatio` indicates limited cash coverage for vendor obligations.
- If `OverdueReceivablesToPayablesRatio` is below `1.00`, overdue customer collections may not cover overdue vendor payments.
- `OperationalWorkingCapital` shows the amount remaining after considering cash, receivables, and vendor payables.
- Unreconciled bank transactions should be investigated before finalizing the cash position.

This result is suitable for the main **Liquidity and Working Capital** dashboard page.

___

## :bust_in_silhouette:
11779000.00	-125000.00	1984593.75	1907937.50	2976937.50	2618900.00	10786656.25	3.96	0.73	200
## :speech_balloon: SSMS
## Liquidity and working-capital interpretation

| Metric | Result |
|---|---:|
| Ledger cash balance | $11,779,000 |
| Net bank cash flow | -$125,000 |
| Outstanding receivables | $1,984,593.75 |
| Overdue receivables | $1,907,937.50 |
| Outstanding payables | $2,976,937.50 |
| Overdue payables | $2,618,900.00 |
| Operational working capital | **$10,786,656.25** |
| Cash-to-payables ratio | **3.96** |
| Overdue receivables-to-payables ratio | **0.73** |
| Unreconciled bank transactions | **200** |

### Findings

- Cash covers outstanding vendor payables approximately **3.96 times**.
- Overdue receivables cover only **73% of overdue payables**.
- The organization has strong reported cash liquidity, but collections and supplier obligations require attention.
- Approximately **96.14% of receivables are overdue**.
- Approximately **88.0% of payables are overdue**.
- There are **200 unreconciled bank transactions**, representing 20% of the 1,000 bank transactions.
- The ledger cash balance and bank cash flow are different measures and should not be directly compared without a formal bank-reconciliation process.

The most urgent operational risks are:

1. Collecting overdue customer balances.
2. Managing the 90+ day vendor payable balance.
3. Reconciling the 200 outstanding bank transactions.

## Next analysis: customer receivables concentration

Run:
```sql
USE FinanceAnalytics;

DECLARE @AsOfDate date = '2024-12-31';

SELECT
    c.CustomerName,
    c.CustomerSegment,
    c.Region,
    COUNT_BIG(i.InvoiceID) AS InvoiceCount,
    CAST(SUM(i.InvoiceAmount) AS decimal(16, 2))
        AS TotalInvoiced,
    CAST(SUM(i.PaidAmount) AS decimal(16, 2))
        AS TotalPaid,
    CAST(SUM(i.InvoiceAmount - i.PaidAmount)
        AS decimal(16, 2)) AS OutstandingAmount,
    CAST(SUM(CASE
        WHEN i.DueDate < @AsOfDate
         AND i.InvoiceAmount > i.PaidAmount
            THEN i.InvoiceAmount - i.PaidAmount
        ELSE 0
    END) AS decimal(16, 2)) AS OverdueAmount
FROM dbo.FactInvoice AS i
INNER JOIN dbo.DimCustomer AS c
    ON c.CustomerID = i.CustomerID
GROUP BY
    c.CustomerName,
    c.CustomerSegment,
    c.Region
ORDER BY
    OutstandingAmount DESC;
```

This identifies the customers with the largest outstanding and overdue receivable balances.

___

## :bust_in_silhouette:
(100 rows affected)

Completion time: 2026-12-08T17:27:01.8931480+01:00
## :speech_balloon: SSMS
The customer receivables query succeeded and returned **100 rows**, matching the 100 synthetic customers.

The result can be used to identify:

- Customers with the largest outstanding balances
- Customers with the largest overdue balances
- Customer-segment exposure
- Regional collection risk

## Next analysis: receivables by customer segment

Run:
```sql
USE FinanceAnalytics;

DECLARE @AsOfDate date = '2024-12-31';

SELECT
    c.CustomerSegment,
    c.Region,
    COUNT_BIG(DISTINCT c.CustomerID) AS CustomerCount,
    COUNT_BIG(i.InvoiceID) AS InvoiceCount,
    CAST(SUM(i.InvoiceAmount) AS decimal(16, 2))
        AS TotalInvoiced,
    CAST(SUM(i.PaidAmount) AS decimal(16, 2))
        AS TotalPaid,
    CAST(SUM(i.InvoiceAmount - i.PaidAmount)
        AS decimal(16, 2)) AS OutstandingAmount,
    CAST(SUM(CASE
        WHEN i.DueDate < @AsOfDate
         AND i.InvoiceAmount > i.PaidAmount
            THEN i.InvoiceAmount - i.PaidAmount
        ELSE 0
    END) AS decimal(16, 2)) AS OverdueAmount
FROM dbo.FactInvoice AS i
INNER JOIN dbo.DimCustomer AS c
    ON c.CustomerID = i.CustomerID
GROUP BY
    c.CustomerSegment,
    c.Region
ORDER BY
    OutstandingAmount DESC;
```

This provides a higher-level view of collection exposure and is more suitable for a management dashboard than the 100-row customer detail result.

___

## :bust_in_silhouette:
Enterprise	West	25	125	1145000.00	377000.00	768000.00	740000.00
SMB	Central	25	125	1184375.00	589250.00	595125.00	568593.75
Consumer	East	25	125	1231250.00	822625.00	408625.00	394625.00
Government	South	25	125	1278125.00	1065281.25	212843.75	204718.75
## :speech_balloon: SSMS
## Receivables by customer segment

| Segment | Invoiced | Paid | Outstanding | Overdue |
|---|---:|---:|---:|---:|
| Enterprise | $1,145,000.00 | $377,000.00 | **$768,000.00** | **$740,000.00** |
| SMB | $1,184,375.00 | $589,250.00 | $595,125.00 | $568,593.75 |
| Consumer | $1,231,250.00 | $822,625.00 | $408,625.00 | $394,625.00 |
| Government | $1,278,125.00 | $1,065,281.25 | $212,843.75 | $204,718.75 |

### Key findings

- **Enterprise** has the highest outstanding balance at **$768,000**.
- Enterprise represents approximately **38.7% of all outstanding receivables**.
- **SMB** has the second-largest exposure at **$595,125**.
- Government customers have the strongest payment performance.
- Consumer customers have the highest paid amount after Government.
- All segments have approximately 95% or more of their outstanding balances overdue, reflecting the synthetic invoice-date design.

### Collection rates

| Segment | Approximate collection rate |
|---|---:|
| Enterprise | 32.9% |
| SMB | 49.7% |
| Consumer | 66.8% |
| Government | 83.4% |

### Collection priority

1. Enterprise customers
2. SMB customers
3. Consumer customers
4. Government customers

The immediate collection focus should be Enterprise and SMB accounts because they represent the largest outstanding exposure.

## Next analysis

The next useful analysis is a **cash-flow forecast**, combining:

- Expected customer collections
- Vendor payments
- Existing cash
- Overdue receivables
- Overdue payables
- Monthly net cash requirements

This will show whether the business can meet upcoming vendor obligations using expected collections and available cash.

___

## :bust_in_silhouette:
proceed
## :speech_balloon: SSMS
Proceed with a **cash-flow exposure forecast** based on outstanding customer invoices and vendor invoices.

This query shows expected collections, expected vendor payments, and net cash exposure by due month:
```sql
USE FinanceAnalytics;

DECLARE @AsOfDate date = '2024-12-31';

WITH CashExposure AS
(
    SELECT
        DATEFROMPARTS(
            YEAR(i.DueDate),
            MONTH(i.DueDate),
            1
        ) AS DueMonth,
        CAST(i.InvoiceAmount - i.PaidAmount AS decimal(16, 2))
            AS ExpectedCollections,
        CAST(0 AS decimal(16, 2)) AS ExpectedVendorPayments
    FROM dbo.FactInvoice AS i
    WHERE i.InvoiceAmount > i.PaidAmount

    UNION ALL

    SELECT
        DATEFROMPARTS(
            YEAR(vi.DueDate),
            MONTH(vi.DueDate),
            1
        ) AS DueMonth,
        CAST(0 AS decimal(16, 2)) AS ExpectedCollections,
        CAST(vi.InvoiceAmount - vi.PaidAmount AS decimal(16, 2))
            AS ExpectedVendorPayments
    FROM dbo.FactVendorInvoice AS vi
    WHERE vi.InvoiceAmount > vi.PaidAmount
),
MonthlyExposure AS
(
    SELECT
        DueMonth,
        SUM(ExpectedCollections) AS ExpectedCollections,
        SUM(ExpectedVendorPayments) AS ExpectedVendorPayments
    FROM CashExposure
    GROUP BY
        DueMonth
)
SELECT
    DueMonth,
    CAST(ExpectedCollections AS decimal(16, 2))
        AS ExpectedCollections,
    CAST(ExpectedVendorPayments AS decimal(16, 2))
        AS ExpectedVendorPayments,
    CAST(
        ExpectedCollections - ExpectedVendorPayments
        AS decimal(16, 2)
    ) AS NetCashExposure,
    CASE
        WHEN DueMonth < DATEFROMPARTS(
            YEAR(@AsOfDate),
            MONTH(@AsOfDate),
            1
        )
            THEN 'Past Due'
        WHEN DueMonth = DATEFROMPARTS(
            YEAR(@AsOfDate),
            MONTH(@AsOfDate),
            1
        )
            THEN 'Current Period'
        ELSE 'Future'
    END AS ExposureStatus
FROM MonthlyExposure
ORDER BY
    DueMonth;
```

## Interpretation

- Positive `NetCashExposure`: expected collections exceed vendor payments.
- Negative `NetCashExposure`: vendor payments exceed expected collections.
- `Past Due`: cash activity that should already have occurred.
- `Current Period`: activity due in the reporting month.
- `Future`: projected cash activity.

This is a cash-exposure forecast rather than a complete cash forecast because it does not yet include payroll, taxes, operating expenses, financing payments, or capital expenditures.

___

## :bust_in_silhouette:
2023-09-01	60093.75	0.00	60093.75	Past Due
2023-10-01	137562.50	0.00	137562.50	Past Due
2023-11-01	125562.50	0.00	125562.50	Past Due
2023-12-01	116812.50	0.00	116812.50	Past Due
2024-01-01	109687.50	0.00	109687.50	Past Due
2024-02-01	134687.50	180512.50	-45825.00	Past Due
2024-03-01	124687.50	180800.00	-56112.50	Past Due
2024-04-01	112187.50	181950.00	-69762.50	Past Due
2024-05-01	111312.50	179362.50	-68050.00	Past Due
2024-06-01	140062.50	186850.00	-46787.50	Past Due
2024-07-01	123062.50	175475.00	-52412.50	Past Due
2024-08-01	130968.75	187862.50	-56893.75	Past Due
2024-09-01	105312.50	248225.00	-142912.50	Past Due
2024-10-01	125937.50	375237.50	-249300.00	Past Due
2024-11-01	135312.50	355162.50	-219850.00	Past Due
2024-12-01	123593.75	370400.00	-246806.25	Current Period
2025-01-01	67750.00	355100.00	-287350.00	Future
## :speech_balloon: SSMS
## Cash-flow exposure analysis

### Overall exposure

- Total expected collections: **$1,984,593.75**
- Total expected vendor payments: **$2,976,937.50**
- Net cash exposure: **-$992,343.75**
- Ledger cash balance: **$11,779,000**

The current cash balance is sufficient to cover the net outstanding exposure, but the accounts receivable and payable timing is unfavorable.

### Key findings

- All customer collections from September 2023 through November 2024 are past due.
- December 2024 is the current reporting period.
- January 2025 is the only future month present in the generated data.
- The largest monthly negative exposure is January 2025: **-$287,350.00**.
- Other significant monthly deficits include:
  - October 2024: **-$249,300.00**
  - December 2024: **-$246,806.25**
  - November 2024: **-$219,850.00**
- From February 2024 onward, expected vendor payments generally exceed expected customer collections.

### Business interpretation

The business has sufficient ledger cash, but it is dependent on cash reserves because:

- Outstanding vendor payments exceed outstanding customer collections.
- Most receivables are overdue.
- Most payables are also overdue.
- Unreconciled bank transactions may make the reported cash position less reliable.

This should be treated as a **cash-exposure analysis**, not a complete forecast, because payroll, taxes, financing, utilities, and capital expenditures are not included.

## Next analysis: cash runway and projected balance

Use the following query to calculate a running projected cash balance:
```sql
USE FinanceAnalytics;

DECLARE @OpeningCash decimal(16, 2);

SELECT
    @OpeningCash = SUM(j.Debit - j.Credit)
FROM dbo.FactJournalEntry AS j
INNER JOIN dbo.DimAccount AS a
    ON a.AccountID = j.AccountID
WHERE a.AccountNumber = '1000';

WITH CashExposure AS
(
    SELECT
        DATEFROMPARTS(YEAR(i.DueDate), MONTH(i.DueDate), 1)
            AS DueMonth,
        CAST(i.InvoiceAmount - i.PaidAmount AS decimal(16, 2))
            AS ExpectedCollections,
        CAST(0 AS decimal(16, 2))
            AS ExpectedVendorPayments
    FROM dbo.FactInvoice AS i
    WHERE i.InvoiceAmount > i.PaidAmount

    UNION ALL

    SELECT
        DATEFROMPARTS(YEAR(vi.DueDate), MONTH(vi.DueDate), 1),
        CAST(0 AS decimal(16, 2)),
        CAST(vi.InvoiceAmount - vi.PaidAmount AS decimal(16, 2))
    FROM dbo.FactVendorInvoice AS vi
    WHERE vi.InvoiceAmount > vi.PaidAmount
),
MonthlyExposure AS
(
    SELECT
        DueMonth,
        SUM(ExpectedCollections) AS ExpectedCollections,
        SUM(ExpectedVendorPayments) AS ExpectedVendorPayments
    FROM CashExposure
    GROUP BY DueMonth
),
RunningExposure AS
(
    SELECT
        DueMonth,
        ExpectedCollections,
        ExpectedVendorPayments,
        ExpectedCollections - ExpectedVendorPayments
            AS NetCashExposure,
        SUM(ExpectedCollections - ExpectedVendorPayments)
            OVER (
                ORDER BY DueMonth
                ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
            ) AS CumulativeExposure
    FROM MonthlyExposure
)
SELECT
    DueMonth,
    CAST(ExpectedCollections AS decimal(16, 2))
        AS ExpectedCollections,
    CAST(ExpectedVendorPayments AS decimal(16, 2))
        AS ExpectedVendorPayments,
    CAST(NetCashExposure AS decimal(16, 2))
        AS NetCashExposure,
    CAST(CumulativeExposure AS decimal(16, 2))
        AS CumulativeExposure,
    CAST(@OpeningCash + CumulativeExposure AS decimal(16, 2))
        AS ProjectedCashBalance
FROM RunningExposure
ORDER BY
    DueMonth;
```

This produces the projected cash balance after collections and vendor payments are applied month by month.

___

## :bust_in_silhouette:
2023-09-01	60093.75	0.00	60093.75	60093.75	11839093.75
2023-10-01	137562.50	0.00	137562.50	197656.25	11976656.25
2023-11-01	125562.50	0.00	125562.50	323218.75	12102218.75
2023-12-01	116812.50	0.00	116812.50	440031.25	12219031.25
2024-01-01	109687.50	0.00	109687.50	549718.75	12328718.75
2024-02-01	134687.50	180512.50	-45825.00	503893.75	12282893.75
2024-03-01	124687.50	180800.00	-56112.50	447781.25	12226781.25
2024-04-01	112187.50	181950.00	-69762.50	378018.75	12157018.75
2024-05-01	111312.50	179362.50	-68050.00	309968.75	12088968.75
2024-06-01	140062.50	186850.00	-46787.50	263181.25	12042181.25
2024-07-01	123062.50	175475.00	-52412.50	210768.75	11989768.75
2024-08-01	130968.75	187862.50	-56893.75	153875.00	11932875.00
2024-09-01	105312.50	248225.00	-142912.50	10962.50	11789962.50
2024-10-01	125937.50	375237.50	-249300.00	-238337.50	11540662.50
2024-11-01	135312.50	355162.50	-219850.00	-458187.50	11320812.50
2024-12-01	123593.75	370400.00	-246806.25	-704993.75	11074006.25
2025-01-01	67750.00	355100.00	-287350.00	-992343.75	10786656.25
## :speech_balloon: SSMS
## Projected cash balance analysis

| Metric | Result |
|---|---:|
| Opening ledger cash | $11,779,000 |
| Total cumulative exposure | -$992,343.75 |
| Final projected cash balance | **$10,786,656.25** |
| Cash reduction | Approximately **8.43%** |
| Lowest projected cash balance | $10,786,656.25 |
| First negative cumulative exposure | October 2024 |

### Key findings

- The projected cash balance remains positive throughout the exposure period.
- The final projected cash balance is approximately **$10.79 million**.
- The largest monthly deficit occurs in January 2025: **-$287,350**.
- Cumulative exposure becomes negative in October 2024.
- The business can cover the modeled receivable and payable exposure using its reported cash balance.
- The modeled exposure reduces available cash by approximately **8.43%**.

### Important limitation

This is not yet a full cash-runway forecast because it excludes:

- Payroll
- Taxes
- Rent and utilities
- Loan payments
- Capital expenditures
- New sales
- New invoices
- New vendor obligations
- Operating cash-flow changes

Also, the forecast applies historical due-date exposure to the opening cash balance. Therefore, it is best interpreted as an **exposure stress test**, not a forward-looking treasury forecast.

## Current financial risk profile

| Risk area | Assessment |
|---|---|
| Cash coverage | Strong under the modeled exposure |
| Receivables | High collection risk |
| Payables | High overdue balance |
| Bank reconciliation | Requires investigation |
| Inventory | Invalid negative balance |
| Equity | Not yet modeled |
| Net profitability | Negative |
| Cash forecast | Positive but incomplete |

## Recommended next stage

The next stage is to build a **management dashboard** with these pages:

1. Executive finance summary
2. Profit and Loss
3. Balance Sheet
4. Cash Flow and Liquidity
5. Accounts Receivable aging
6. Accounts Payable aging
7. Budget versus actual
8. Department performance
9. Customer and vendor concentration
10. Data-quality and accounting controls

The most important production corrections before publishing the dashboard are:

- Add opening equity.
- Correct inventory accounting.
- Record vendor payments against accounts payable.
- Reconcile ledger cash to bank transactions.
- Add payroll, tax, loan, and capital expenditure forecasts.
- Use a consistent reporting date across all statements.

___

## :bust_in_silhouette:
provide clear outlines and steps
## :speech_balloon: SSMS
# Finance Analytics Roadmap

## Phase 1: Database foundation

### Step 1: Verify the SQL Server connection

Confirm:
```plaintext
Server: SOLUTION
Database: FinanceAnalytics
```

Run:
```sql
SELECT
    DB_NAME() AS CurrentDatabase,
    @@SERVERNAME AS ServerName,
    @@VERSION AS SqlServerVersion;
```

### Step 2: Verify table inventory

Confirm that these tables exist:
```plaintext
DimDate
DimAccount
DimDepartment
DimCustomer
DimVendor
FactJournalEntry
FactInvoice
FactPayment
FactBudget
FactBankTransaction
FactVendorInvoice
FactVendorPayment
```

### Step 3: Verify row counts

Expected core data:
```plaintext
FactJournalEntry: 10,000 original rows plus generated aligned actuals
FactInvoice: 500
FactPayment: 416
FactBudget: 768
FactBankTransaction: 1,000
FactVendorInvoice: 500
FactVendorPayment: 375
```

---

# Phase 2: Accounting controls

## Step 4: Validate journal balance

Acceptance rule:
```plaintext
Total debits = Total credits
Unbalanced journal numbers = 0
```

This confirms that the double-entry journal is mathematically valid.

## Step 5: Validate the accounting equation

Use:
```plaintext
Assets = Liabilities + Equity + Net Income
```

Acceptance rule:
```plaintext
BalanceDifference = 0.00
```

The current model satisfies this control.

## Step 6: Review accounting exceptions

Investigate:

- Negative inventory
- Zero equity
- High accounts payable
- Unreconciled bank transactions
- Revenue or expense accounts with missing activity

These are modeling issues, not SQL errors.

---

# Phase 3: Core financial statements

## Step 7: Generate the Profit and Loss statement

Calculate:
```plaintext
Revenue
- Cost of Goods Sold
= Gross Profit

Gross Profit
- Operating Expenses
= Net Income
```

Required KPIs:

- Total revenue
- COGS
- Gross profit
- Gross margin
- Operating expenses
- Net income
- Net profit margin

Current result:
```plaintext
Revenue:              $18,654,375
COGS:                  $4,819,140
Gross profit:         $13,835,235
Total expenses:       $23,776,165
Net income:           -$5,121,790
Net profit margin:       -27.46%
```

## Step 8: Generate the Balance Sheet

Classify balances into:
```plaintext
Assets
Liabilities
Equity
Current earnings
```

Required KPIs:

- Cash
- Accounts receivable
- Inventory
- Total assets
- Accounts payable
- Total liabilities
- Equity
- Working capital
- Balance difference

Current modeling issues:

- Inventory: negative `$3,333,000`
- Equity: `$0`
- Accounts payable: `$17,008,040`

## Step 9: Generate the Cash Flow statement

Analyze:

- Bank deposits
- Bank withdrawals
- Net cash flow
- Reconciled transactions
- Unreconciled transactions
- Monthly cash exposure

Current results:
```plaintext
Net bank cash flow:          -$125,000
Unreconciled transactions:    200
Reconciliation rate:           80%
```

---

# Phase 4: Working-capital analysis

## Step 10: Analyze Accounts Receivable

Required measures:

- Total invoiced
- Total paid
- Outstanding receivables
- Current receivables
- 1–30 days overdue
- 31–60 days overdue
- 61–90 days overdue
- 90+ days overdue
- Collection rate

Current results:
```plaintext
Outstanding receivables: $1,984,593.75
Overdue receivables:     $1,907,937.50
```

## Step 11: Analyze Accounts Payable

Required measures:

- Total vendor invoices
- Total paid
- Outstanding payables
- Current payables
- Overdue payables
- 90+ day payables
- Vendor concentration

Current results:
```plaintext
Outstanding payables: $2,976,937.50
Overdue payables:     $2,618,900.00
```

## Step 12: Analyze liquidity

Required KPIs:

- Current ratio
- Quick ratio
- Cash-to-payables ratio
- Overdue receivables-to-payables ratio
- Operational working capital

Current results:
```plaintext
Current ratio:                       0.70
Quick ratio:                         0.89
Cash-to-payables ratio:              3.96
Overdue receivables/payables ratio:  0.73
Operational working capital:         $10,786,656.25
```

---

# Phase 5: Management analysis

## Step 13: Analyze budget versus actual

Compare:
```plaintext
Budget revenue versus actual revenue
Budget expenses versus actual expenses
Budget net income versus actual net income
```

Analyze at three levels:

1. Annual
2. Monthly
3. Department and account

Current annual result:
```plaintext
Budget revenue:       $33,120,000
Actual revenue:       $13,661,250
Budget expenses:      $18,288,000
Actual expenses:      $18,848,415
Budget net income:    $14,832,000
Actual net income:    -$5,187,165
```

## Step 14: Analyze departments

Rank departments by:

- Revenue variance
- Expense variance
- Actual net income
- Net-income variance
- Percentage of budget achieved

Current highest risk:
```plaintext
Customer Success
Human Resources
Finance
Sales
```

Current strongest relative performer:
```plaintext
Operations
```

## Step 15: Analyze expense concentration

Rank expenses by:

- Account
- Department
- Cost center
- Percentage of total expense

Use this to identify cost-reduction priorities.

## Step 16: Analyze customer concentration

Rank customers by:

- Total invoiced
- Total paid
- Outstanding balance
- Overdue balance
- Collection rate

Current highest receivable risk:
```plaintext
Enterprise customers
SMB customers
```

## Step 17: Analyze vendor concentration

Rank vendors by:

- Total invoiced
- Total paid
- Outstanding payable
- Overdue payable
- Vendor category
- Region

Use this to identify supplier dependency and payment risk.

---

# Phase 6: Forecasting

## Step 18: Build cash exposure forecast

Combine:
```plaintext
Customer collections
- Vendor payments
= Net cash exposure
```

Current modeled result:
```plaintext
Total expected collections:     $1,984,593.75
Total expected payments:        $2,976,937.50
Net exposure:                    -$992,343.75
Projected cash balance:       $10,786,656.25
```

## Step 19: Add realistic cash-flow drivers

Add forecast data for:

- Payroll
- Taxes
- Rent
- Utilities
- Loan payments
- Capital expenditures
- New sales
- New customer invoices
- New vendor invoices

Without these items, the current result is an exposure stress test rather than a complete forecast.

---

# Phase 7: Data-quality and model improvements

## Step 20: Correct inventory accounting

Record inventory purchases as:
```plaintext
Debit: Inventory
Credit: Accounts Payable or Cash
```

Record inventory usage as:
```plaintext
Debit: Cost of Goods Sold
Credit: Inventory
```

This should eliminate the negative inventory balance.

## Step 21: Add opening equity

Record the initial funding:
```plaintext
Debit: Cash
Credit: Common Stock or Opening Equity
```

This makes the balance sheet more economically meaningful.

## Step 22: Record accounts-payable payments

When a vendor payment occurs:
```plaintext
Debit: Accounts Payable
Credit: Cash
```

This prevents accounts payable from growing without offsetting payments.

## Step 23: Reconcile bank transactions

For each bank transaction, classify it as:
```plaintext
Matched
Unmatched
Timing Difference
Duplicate
Exception
```

The current model has 200 unreconciled transactions.

---

# Phase 8: Dashboard construction

## Dashboard page 1: Executive summary

Display:

- Revenue
- Net income
- Net margin
- Cash
- Accounts receivable
- Accounts payable
- Current ratio
- Quick ratio
- Budget variance

## Dashboard page 2: Profit and Loss

Visuals:

- Monthly revenue
- Monthly expenses
- Gross profit
- Net income
- Margin trend

## Dashboard page 3: Balance Sheet

Visuals:

- Assets
- Liabilities
- Equity
- Working capital
- Accounting control status

## Dashboard page 4: Cash and liquidity

Visuals:

- Monthly deposits and withdrawals
- Projected cash balance
- Cash-to-payables ratio
- Reconciliation status

## Dashboard page 5: Receivables

Visuals:

- AR aging
- Overdue customers
- Collection rate
- Segment exposure

## Dashboard page 6: Payables

Visuals:

- AP aging
- Overdue vendors
- Vendor concentration
- Upcoming payment exposure

## Dashboard page 7: Budget performance

Visuals:

- Budget versus actual revenue
- Budget versus actual expenses
- Department variance
- Net-income variance

---

# Recommended execution order

Run the analysis in this sequence:

1. Journal balance control
2. Accounting equation control
3. Profit and Loss
4. Balance Sheet
5. Cash Flow
6. Accounts Receivable aging
7. Accounts Payable aging
8. Liquidity KPIs
9. Expense concentration
10. Customer concentration
11. Vendor concentration
12. Monthly cash exposure
13. Budget versus actual
14. Department analysis
15. Dashboard preparation

The current database is ready for comprehensive analysis. The main remaining work is improving the synthetic accounting assumptions so that inventory, equity, payables, and cash reconciliation represent realistic business processes.
