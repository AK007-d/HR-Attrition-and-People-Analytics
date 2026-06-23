"""
01_data_cleaning.py
HR Attrition & People Analytics — IBM HR Dataset
--------------------------------------------------
Cleans raw IBM HR data, encodes categoricals, derives
feature bands, and exports analysis-ready CSV.

Input  : input/ibm_hr_attrition.csv
Outputs: data/cleaned_hr.csv
"""

import pandas as pd
import numpy as np
import os

INPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'input')
DATA_DIR  = os.path.join(os.path.dirname(__file__), '..', 'data')
os.makedirs(DATA_DIR, exist_ok=True)

# ── 1. Load ───────────────────────────────────────────────────
df = pd.read_csv(f'{INPUT_DIR}/ibm_hr_attrition.csv')
print(f"Raw rows : {len(df):,}")
print(f"Columns  : {len(df.columns)}")

# ── 2. Drop constant / irrelevant columns ─────────────────────
df = df.drop(columns=['EmployeeCount', 'Over18', 'StandardHours'])

# ── 3. Binary encode Attrition and OverTime ───────────────────
df['Attrition_Flag'] = (df['Attrition'] == 'Yes').astype(int)
df['OverTime_Flag']  = (df['OverTime']  == 'Yes').astype(int)

# ── 4. Tenure bands ───────────────────────────────────────────
def tenure_band(y):
    if y <= 1:   return '0_New (0-1 yrs)'
    if y <= 3:   return '1_Early (2-3 yrs)'
    if y <= 7:   return '2_Mid (4-7 yrs)'
    if y <= 15:  return '3_Senior (8-15 yrs)'
    return           '4_Veteran (15+ yrs)'

df['TenureBand'] = df['YearsAtCompany'].apply(tenure_band)

# ── 5. Income bands ───────────────────────────────────────────
df['IncomeBand'] = pd.qcut(
    df['MonthlyIncome'], q=4,
    labels=['Low', 'Mid-Low', 'Mid-High', 'High']
)

# ── 6. Age bands ──────────────────────────────────────────────
def age_band(a):
    if a < 25:  return 'Under 25'
    if a < 35:  return '25-34'
    if a < 45:  return '35-44'
    if a < 55:  return '45-54'
    return          '55+'

df['AgeBand'] = df['Age'].apply(age_band)

# ── 7. Composite satisfaction score (avg of 4 factors) ────────
df['SatisfactionScore'] = (
    df['JobSatisfaction'] +
    df['EnvironmentSatisfaction'] +
    df['RelationshipSatisfaction'] +
    df['WorkLifeBalance']
) / 4

df['SatisfactionScore'] = df['SatisfactionScore'].round(2)

# ── 8. Satisfaction tier ──────────────────────────────────────
def sat_tier(s):
    if s >= 3.5: return 'High'
    if s >= 2.5: return 'Medium'
    return           'Low'

df['SatisfactionTier'] = df['SatisfactionScore'].apply(sat_tier)

# ── 9. Export ─────────────────────────────────────────────────
df.to_csv(f'{DATA_DIR}/cleaned_hr.csv', index=False)

print(f"\nClean rows        : {len(df):,}")
print(f"Attrition rate    : {df['Attrition_Flag'].mean()*100:.1f}%")
print(f"Churned employees : {df['Attrition_Flag'].sum()}")
print(f"Active employees  : {(df['Attrition_Flag']==0).sum()}")
print(f"Departments       : {df['Department'].nunique()}")
print(f"Job roles         : {df['JobRole'].nunique()}")
print(f"Avg monthly income: ${df['MonthlyIncome'].mean():,.0f}")
print(f"OverTime workers  : {df['OverTime_Flag'].sum()} ({df['OverTime_Flag'].mean()*100:.1f}%)")
print(f"\n[01] Cleaning complete -> data/cleaned_hr.csv")
