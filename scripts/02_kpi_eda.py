"""
STEP 2: KPI Calculation & Exploratory Data Analysis
Produces the exact numbers to quote in the interview - all computed from
the synthetic dataset generated in Step 1.
"""

import pandas as pd
import numpy as np

DATA = "/home/claude/SC_Control_Tower/data/"

fact_orders = pd.read_csv(DATA + "fact_orders.csv", parse_dates=[
    "OrderDate", "RequestedDeliveryDate", "ProductionStartDate",
    "ProductionCompleteDate", "DispatchDate", "ActualDeliveryDate"
])
dim_plant = pd.read_csv(DATA + "dim_plant.csv")
dim_supplier = pd.read_csv(DATA + "dim_supplier.csv")
fact_procurement = pd.read_csv(DATA + "fact_procurement.csv", parse_dates=[
    "PODate", "ExpectedDeliveryDate", "ActualDeliveryDate"
])
fact_inventory = pd.read_csv(DATA + "fact_inventory.csv")

delivered = fact_orders[fact_orders["OrderStatus"] == "Delivered"].copy()

print("=" * 70)
print("1. OTIF (On-Time-In-Full) - Company Wide")
print("=" * 70)
otif = 100 * (1 - delivered["IsLate"].mean())
print(f"OTIF % (delivered orders) = {otif:.1f}%")
print(f"Total delivered orders analyzed = {len(delivered):,}")

print("\n" + "=" * 70)
print("2. Plant-wise On-Time Delivery %")
print("=" * 70)
plant_perf = delivered.merge(dim_plant, on="PlantID")
plant_otd = plant_perf.groupby("PlantName")["IsLate"].agg(
    LateCount="sum", TotalOrders="count"
)
plant_otd["OnTimeDeliveryPct"] = 100 * (1 - plant_otd["LateCount"] / plant_otd["TotalOrders"])
plant_otd = plant_otd.sort_values("OnTimeDeliveryPct")
print(plant_otd.round(1))

print("\n" + "=" * 70)
print("3. Delay Reason Breakdown (of late orders)")
print("=" * 70)
late_orders = delivered[delivered["IsLate"] == True]
reason_pct = (late_orders["DelayReasonCode"].value_counts(normalize=True) * 100).round(1)
print(reason_pct)

print("\n" + "=" * 70)
print("4. Supplier On-Time Delivery % (Procurement)")
print("=" * 70)
supplier_perf = fact_procurement.merge(dim_supplier, on="SupplierID")
sup_otd = supplier_perf.groupby("SupplierName")["IsLateDelivery"].agg(
    LateCount="sum", TotalPOs="count"
)
sup_otd["OnTimeDeliveryPct"] = 100 * (1 - sup_otd["LateCount"] / sup_otd["TotalPOs"])
sup_otd = sup_otd.sort_values("OnTimeDeliveryPct")
print(sup_otd.round(1).head(6))

print("\n" + "=" * 70)
print("5. Order Cancellation Rate")
print("=" * 70)
cancel_rate = 100 * (fact_orders["OrderStatus"] == "Cancelled").mean()
print(f"Cancellation Rate = {cancel_rate:.1f}%")

print("\n" + "=" * 70)
print("6. Partial Shipment Rate (delivered orders)")
print("=" * 70)
partial_rate = 100 * delivered["IsPartialShipment"].mean()
print(f"Partial Shipment Rate = {partial_rate:.1f}%")

print("\n" + "=" * 70)
print("7. Stockout Rate (last 180 days)")
print("=" * 70)
stockout_rate = 100 * fact_inventory["StockoutFlag"].mean()
print(f"Overall Stockout Rate = {stockout_rate:.1f}% of plant-product-days")
stockout_by_plant = fact_inventory.merge(dim_plant, on="PlantID").groupby("PlantName")["StockoutFlag"].mean() * 100
print("\nStockout % by Plant:")
print(stockout_by_plant.round(1).sort_values(ascending=False))

print("\n" + "=" * 70)
print("8. Festival Season Demand Spike")
print("=" * 70)
festival_orders = fact_orders["IsFestivalOrder"].sum()
non_festival_daily_avg = fact_orders[~fact_orders["IsFestivalOrder"]].shape[0] / (1096 - 138)
festival_daily_avg = festival_orders / 138  # ~46 days/year x 3 years
print(f"Avg orders/day in festival season: {festival_daily_avg:.1f}")
print(f"Avg orders/day rest of year: {non_festival_daily_avg:.1f}")
print(f"Demand spike: {100*(festival_daily_avg/non_festival_daily_avg - 1):.0f}% higher during festival season")

print("\n" + "=" * 70)
print("9. Order Cycle Time Breakdown (avg days, delivered orders only)")
print("=" * 70)
delivered["ProductionLeadDays"] = (delivered["ProductionCompleteDate"] - delivered["ProductionStartDate"]).dt.days
delivered["DispatchLagDays"] = (delivered["DispatchDate"] - delivered["ProductionCompleteDate"]).dt.days
delivered["TransitDays"] = (delivered["ActualDeliveryDate"] - delivered["DispatchDate"]).dt.days
delivered["TotalOrderCycleDays"] = (delivered["ActualDeliveryDate"] - delivered["OrderDate"]).dt.days
print(f"Avg Production Lead Time: {delivered['ProductionLeadDays'].mean():.1f} days")
print(f"Avg Dispatch Lag: {delivered['DispatchLagDays'].mean():.1f} days")
print(f"Avg Transit Time: {delivered['TransitDays'].mean():.1f} days")
print(f"Avg Total Order Cycle Time: {delivered['TotalOrderCycleDays'].mean():.1f} days")

print("\n" + "=" * 70)
print("10. Revenue At Risk (late + in-production orders past due)")
print("=" * 70)
revenue_at_risk = late_orders["OrderValue"].sum()
total_revenue = delivered["OrderValue"].sum()
print(f"Revenue lost to SLA breach context (late delivered orders): Rs {revenue_at_risk:,.0f}")
print(f"Total delivered revenue analyzed: Rs {total_revenue:,.0f}")
print(f"% of revenue from late orders: {100*revenue_at_risk/total_revenue:.1f}%")
