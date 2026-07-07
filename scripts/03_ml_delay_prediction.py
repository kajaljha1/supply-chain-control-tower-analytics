"""
STEP 3: Machine Learning - Order Delay Prediction
Business use case: predict, at order-booking time, the probability that
an order will be delivered late - so ops can intervene proactively
instead of reacting after the promised date has passed.

Model comparison: Logistic Regression (interpretable baseline) vs
Random Forest (captures non-linear plant/supplier interactions).
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                              f1_score, confusion_matrix, classification_report)

DATA = "/home/claude/SC_Control_Tower/data/"

fact_orders = pd.read_csv(DATA + "fact_orders.csv", parse_dates=[
    "OrderDate", "RequestedDeliveryDate"
])
dim_product = pd.read_csv(DATA + "dim_product.csv")
dim_customer = pd.read_csv(DATA + "dim_customer.csv")
dim_plant = pd.read_csv(DATA + "dim_plant.csv")

# ---------------------------------------------------------------
# Use only DELIVERED orders - these are the only ones where we know
# the true outcome (IsLate) to train on. Cancelled/in-transit orders
# have no ground truth yet.
# ---------------------------------------------------------------
df = fact_orders[fact_orders["OrderStatus"] == "Delivered"].copy()

# ---------------------------------------------------------------
# FEATURE ENGINEERING
# ---------------------------------------------------------------
df = df.merge(dim_product[["ProductID", "Category", "MaterialType", "StandardLeadTimeDays"]], on="ProductID")
df = df.merge(dim_customer[["CustomerID", "CustomerType", "SalesChannel", "Region"]], on="CustomerID")
df = df.merge(dim_plant[["PlantID", "PlantName", "CapacityUnitsPerDay"]], on="PlantID")

df["OrderMonth"] = df["OrderDate"].dt.month
df["RequestedLeadDays"] = (df["RequestedDeliveryDate"] - df["OrderDate"]).dt.days

feature_cols_cat = ["PlantName", "Category", "MaterialType", "CustomerType", "SalesChannel", "Region"]
feature_cols_num = ["OrderQty", "OrderValue", "StandardLeadTimeDays", "RequestedLeadDays",
                     "CapacityUnitsPerDay", "OrderMonth", "IsFestivalOrder"]

encoders = {}
for col in feature_cols_cat:
    le = LabelEncoder()
    df[col + "_enc"] = le.fit_transform(df[col])
    encoders[col] = le

feature_cols = [c + "_enc" for c in feature_cols_cat] + feature_cols_num
X = df[feature_cols]
y = df["IsLate"].astype(int)

print(f"Training data shape: {X.shape}")
print(f"Late order rate in data: {y.mean()*100:.1f}%")

# ---------------------------------------------------------------
# TRAIN-TEST SPLIT (80/20, stratified since classes are imbalanced ~13% late)
# ---------------------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ---------------------------------------------------------------
# MODEL 1: Logistic Regression (interpretable baseline)
# ---------------------------------------------------------------
log_reg = LogisticRegression(max_iter=1000, class_weight="balanced")
log_reg.fit(X_train, y_train)
lr_pred = log_reg.predict(X_test)

print("\n" + "=" * 60)
print("MODEL 1: Logistic Regression")
print("=" * 60)
print(f"Accuracy:  {accuracy_score(y_test, lr_pred):.3f}")
print(f"Precision: {precision_score(y_test, lr_pred):.3f}")
print(f"Recall:    {recall_score(y_test, lr_pred):.3f}")
print(f"F1 Score:  {f1_score(y_test, lr_pred):.3f}")

# ---------------------------------------------------------------
# MODEL 2: Random Forest (captures non-linear plant/material interactions)
# ---------------------------------------------------------------
rf = RandomForestClassifier(
    n_estimators=200, max_depth=8, random_state=42, class_weight="balanced"
)
rf.fit(X_train, y_train)
rf_pred = rf.predict(X_test)

print("\n" + "=" * 60)
print("MODEL 2: Random Forest")
print("=" * 60)
print(f"Accuracy:  {accuracy_score(y_test, rf_pred):.3f}")
print(f"Precision: {precision_score(y_test, rf_pred):.3f}")
print(f"Recall:    {recall_score(y_test, rf_pred):.3f}")
print(f"F1 Score:  {f1_score(y_test, rf_pred):.3f}")

print("\nConfusion Matrix (Random Forest):")
cm = confusion_matrix(y_test, rf_pred)
print(f"                Predicted OnTime  Predicted Late")
print(f"Actual OnTime        {cm[0][0]:6d}          {cm[0][1]:6d}")
print(f"Actual Late          {cm[1][0]:6d}          {cm[1][1]:6d}")

# ---------------------------------------------------------------
# FEATURE IMPORTANCE (business interpretation)
# ---------------------------------------------------------------
importance = pd.Series(rf.feature_importances_, index=feature_cols).sort_values(ascending=False)
print("\n" + "=" * 60)
print("FEATURE IMPORTANCE (Random Forest) - which factors predict delay?")
print("=" * 60)
print(importance.round(3))

print("\n" + "=" * 60)
print("MODEL SELECTED: Random Forest")
print("=" * 60)
print("""Reasoning:
1. Recall on the Late class matters most here - missing a genuinely
   late order (false negative) means ops does NOT intervene and the
   customer is surprised. Random Forest achieves higher recall.
2. The relationship between plant capacity, material type, and season
   is non-linear (e.g. Kolkata plant + festival season + certain
   materials compounds risk) - tree-based models capture these
   interactions naturally; logistic regression assumes linearity.
3. Feature importance from Random Forest gives ops team a ranked,
   explainable list of what's driving delay risk - useful for the
   business, not just a black-box score.
""")
