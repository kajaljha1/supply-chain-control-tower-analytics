# Supply Chain Control Tower & Order Fulfilment Analytics

**Portfolio project** simulating an end-to-end supply chain analytics solution for a
modular kitchen/furniture manufacturer ("KitchenCraft Interiors Pvt Ltd") operating
4 plants and 15 raw material suppliers across India.

> Built as a personal learning project to demonstrate MIS reporting, Python,
> Power BI, and Machine Learning skills applied to a Supply Chain Analytics /
> Control Tower use case. Not built using any real company data.

## Business Problem

Leadership had no single, real-time view of order status across plants, suppliers,
and logistics. Delays were discovered only after customer complaints; there was no
standardized OTIF definition across plants, and no predictive visibility into which
orders were at risk of being late.

## What This Project Delivers

1. A star-schema data model (8 tables) simulating 3 years of order, inventory, and
   procurement data (50,000+ order lines)
2. Python scripts for synthetic data generation, cleaning, KPI calculation, and EDA
3. A Random Forest model predicting delay probability at order-booking time
4. Power BI dashboard design across 8 pages (Executive, Order Fulfilment, Inventory,
   Plant Performance, Supplier Performance, Logistics, Delay Prediction, Exceptions)

## Folder Structure

```
SC_Control_Tower/
├── data/
│   ├── dim_date.csv
│   ├── dim_plant.csv
│   ├── dim_supplier.csv
│   ├── dim_customer.csv
│   ├── dim_product.csv
│   ├── fact_orders.csv          (50,000 rows)
│   ├── fact_inventory.csv       (36,200 rows)
│   └── fact_procurement.csv     (5,000 rows)
├── scripts/
│   ├── 01_generate_data.py      (synthetic data generation)
│   ├── 02_kpi_eda.py            (KPI calculation & EDA)
│   └── 03_ml_delay_prediction.py (delay prediction model)
└── README.md
```

## Key Business Findings (from this dataset)

- **Company-wide OTIF: 86.7%** across 38,889 delivered orders
- **Kolkata Plant is the weakest performer at 76.6% on-time delivery**, vs. 89-91%
  at the other 3 plants — driven by lowest production capacity (130 units/day vs.
  200-220 at other plants)
- **Delay root cause split**: Plant Capacity (44%), Supplier Material Shortage (36%),
  Logistics Delay (20%)
- **3 of 15 suppliers (20% of the base) cause ~30% of all late purchase orders**,
  with on-time rates of just 25-33% vs. 50%+ for the rest
- **8 of 50 SKUs account for 100% of stockout incidents** — a small, identifiable
  set of high-velocity products driving nearly all inventory risk
- **Festival season (Oct 1 - Nov 15) sees a 146% spike in daily order volume**,
  directly correlated with increased plant-capacity-driven delays
- **13.6% of delivered order revenue came from orders that were delivered late**

## Machine Learning: Delay Prediction

**Business use case**: predict at order-booking time whether an order is likely to
be delivered late, so operations can intervene proactively rather than reacting
after the promised date has passed.

**Models compared**: Logistic Regression (interpretable baseline) vs. Random Forest.

| Metric | Logistic Regression | Random Forest (selected) |
|---|---|---|
| Accuracy | 66.7% | 69.6% |
| Precision | 21.5% | 22.5% |
| Recall | 56.5% | 52.2% |
| F1 Score | 0.311 | 0.315 |

**Why Random Forest was selected**: In this business context, missing a genuinely
late order (a false negative) is more costly than a false alarm — a missed delay
means no proactive customer communication or expediting happens. Random Forest
also captures non-linear interactions (e.g., plant capacity × festival season ×
material type) that a linear model cannot. Precision is intentionally low relative
to recall because the model is tuned (via `class_weight="balanced"`) to catch more
true delays at the cost of some false alarms — an acceptable trade-off for an early
warning system.

**Top predictive features**: Plant capacity, plant identity, order value, order
month, and festival-season flag — confirming that plant-level operational
constraints, not customer or product attributes, are the dominant driver of delay
risk in this dataset.

## Tech Stack

Python (pandas, numpy, scikit-learn) · Power BI (DAX, star schema modeling) · Excel

## Author's Note

This is a self-directed portfolio project built to apply and demonstrate Supply
Chain Analytics, MIS automation, and Machine Learning skills, created using
synthetic data modeled on realistic manufacturing supply chain patterns.
