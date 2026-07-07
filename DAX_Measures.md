# DAX Measures — Supply Chain Control Tower

Paste these into Power BI once `fact_orders`, `fact_inventory`, `fact_procurement`
and dimension tables are loaded and relationships are built (fact tables joined to
dimensions via *Key columns, single direction, Date table marked as Date Table).

```DAX
-- Core order counts
Total Orders = COUNTROWS(fact_orders)

Delivered Orders =
CALCULATE([Total Orders], fact_orders[OrderStatus] = "Delivered")

Late Orders =
CALCULATE([Total Orders], fact_orders[OrderStatus] = "Delivered", fact_orders[IsLate] = TRUE)

-- OTIF: the single most important KPI on the Executive page
OTIF % =
DIVIDE([Delivered Orders] - [Late Orders], [Delivered Orders], 0)

-- Cancellation rate
Cancellation Rate % =
DIVIDE(
    CALCULATE([Total Orders], fact_orders[OrderStatus] = "Cancelled"),
    [Total Orders], 0
)

-- Partial shipment rate
Partial Shipment Rate % =
DIVIDE(
    CALCULATE([Delivered Orders], fact_orders[IsPartialShipment] = TRUE),
    [Delivered Orders], 0
)

-- Revenue at risk from late orders
Revenue At Risk =
CALCULATE(SUM(fact_orders[OrderValue]), fact_orders[IsLate] = TRUE)

-- Average order cycle time (requires ProductionStart/Complete/Dispatch/Delivery date columns)
Avg Order Cycle Days =
AVERAGEX(
    FILTER(fact_orders, fact_orders[OrderStatus] = "Delivered"),
    DATEDIFF(fact_orders[OrderDate], fact_orders[ActualDeliveryDate], DAY)
)

-- Plant-level OTIF (used on Plant Performance page; auto-filters via slicer)
Plant OTIF % =
VAR DeliveredAtPlant = CALCULATE([Delivered Orders])
VAR LateAtPlant = CALCULATE([Late Orders])
RETURN DIVIDE(DeliveredAtPlant - LateAtPlant, DeliveredAtPlant, 0)

-- Supplier on-time delivery (from fact_procurement)
Supplier OTD % =
VAR TotalPOs = COUNTROWS(fact_procurement)
VAR LatePOs = CALCULATE(COUNTROWS(fact_procurement), fact_procurement[IsLateDelivery] = TRUE)
RETURN DIVIDE(TotalPOs - LatePOs, TotalPOs, 0)

-- Stockout rate (from fact_inventory)
Stockout Rate % =
DIVIDE(
    CALCULATE(COUNTROWS(fact_inventory), fact_inventory[StockoutFlag] = TRUE),
    COUNTROWS(fact_inventory), 0
)

-- Year-over-year OTIF comparison (requires marked Date table)
OTIF % LY =
CALCULATE([OTIF %], SAMEPERIODLASTYEAR(dim_date[Date]))

OTIF % YoY Change =
[OTIF %] - [OTIF % LY]

-- Delay reason concentration (for Exceptions page donut chart)
% of Late Orders by Reason =
DIVIDE(
    CALCULATE([Late Orders], ALLEXCEPT(fact_orders, fact_orders[DelayReasonCode])),
    [Late Orders], 0
)
```

### Why these specific DAX patterns (interview talking points)

- **`DIVIDE()` instead of `/`**: avoids divide-by-zero errors when a filter context
  returns no rows (e.g., a plant with zero orders in a selected date range) — `/`
  would throw an error, `DIVIDE` returns a blank or the specified default.
- **`CALCULATE` with explicit filter arguments** rather than pre-filtering the table:
  keeps the measure dynamic so it responds correctly to any slicer/filter combination
  on the report page, not just the one scenario I originally wrote it for.
- **`VAR` blocks in Plant OTIF %**: makes the DAX readable and avoids calculating
  the same `CALCULATE` twice, which would hurt performance at scale.
- **`SAMEPERIODLASTYEAR`**: requires a proper Date dimension marked as the official
  Date table — this is *why* the star schema has a dedicated `dim_date` rather than
  using raw date columns directly in the fact table.
