"""
02_attrition_analysis.py
HR Attrition & People Analytics — IBM HR Dataset
--------------------------------------------------
Deep-dive attrition analysis across departments, roles,
age, income, overtime, and satisfaction dimensions.

Input  : data/cleaned_hr.csv
Outputs: data/attrition_analysis.csv
         outputs/chart_attrition_by_dept.png
         outputs/chart_attrition_by_role.png
         outputs/chart_overtime_impact.png
         outputs/chart_income_vs_attrition.png
         outputs/chart_satisfaction_vs_attrition.png
"""

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUT_DIR  = os.path.join(os.path.dirname(__file__), '..', 'outputs')
os.makedirs(OUT_DIR, exist_ok=True)

BG     = '#0f1117'
PANEL  = '#1a1d27'
GREEN  = '#2ecc71'
RED    = '#e74c3c'
BLUE   = '#3498db'
ORANGE = '#e67e22'
PURPLE = '#9b59b6'
GREY   = '#aaaaaa'
WHITE  = 'white'

def styled_ax(ax, title='', xlabel='', ylabel=''):
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=GREY, labelsize=9)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#333')
    ax.spines['bottom'].set_color('#333')
    ax.grid(axis='y', color='#252535', linewidth=0.8)
    if title:  ax.set_title(title,  color=WHITE, fontsize=11, fontweight='bold', pad=10)
    if xlabel: ax.set_xlabel(xlabel, color=GREY,  fontsize=9)
    if ylabel: ax.set_ylabel(ylabel, color=GREY,  fontsize=9)

df = pd.read_csv(f'{DATA_DIR}/cleaned_hr.csv')
print(f"Loaded {len(df):,} employees")

# ── 1. Attrition by Department ────────────────────────────────
dept = df.groupby('Department').agg(
    Total      = ('Attrition_Flag', 'count'),
    Churned    = ('Attrition_Flag', 'sum'),
    AvgIncome  = ('MonthlyIncome',  'mean'),
    AvgSat     = ('SatisfactionScore', 'mean'),
    AvgTenure  = ('YearsAtCompany', 'mean')
).reset_index()
dept['AttritionRate'] = (dept['Churned'] / dept['Total'] * 100).round(1)
dept.to_csv(f'{DATA_DIR}/attrition_by_dept.csv', index=False)

# ── 2. Attrition by Job Role ──────────────────────────────────
role = df.groupby('JobRole').agg(
    Total      = ('Attrition_Flag', 'count'),
    Churned    = ('Attrition_Flag', 'sum'),
    AvgIncome  = ('MonthlyIncome',  'mean'),
    AvgSat     = ('SatisfactionScore', 'mean'),
    AvgTenure  = ('YearsAtCompany', 'mean'),
    OvertimePct= ('OverTime_Flag',  'mean')
).reset_index()
role['AttritionRate'] = (role['Churned'] / role['Total'] * 100).round(1)
role['OvertimePct']   = (role['OvertimePct'] * 100).round(1)
role.to_csv(f'{DATA_DIR}/attrition_by_role.csv', index=False)

# ── 3. Attrition by key dimensions ───────────────────────────
summary_rows = []

for col, label in [
    ('TenureBand',       'Tenure Band'),
    ('AgeBand',          'Age Band'),
    ('IncomeBand',       'Income Band'),
    ('SatisfactionTier', 'Satisfaction Tier'),
    ('BusinessTravel',   'Business Travel'),
]:
    grp = df.groupby(col).agg(
        Total   = ('Attrition_Flag', 'count'),
        Churned = ('Attrition_Flag', 'sum')
    ).reset_index()
    grp['AttritionRate'] = (grp['Churned'] / grp['Total'] * 100).round(1)
    grp['Dimension'] = label
    grp = grp.rename(columns={col: 'Category'})
    summary_rows.append(grp)

attrition_summary = pd.concat(summary_rows, ignore_index=True)
attrition_summary.to_csv(f'{DATA_DIR}/attrition_analysis.csv', index=False)

# ── CHART 1: Attrition rate by Department ────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Attrition Rate by Department', '', 'Attrition Rate (%)')
colors = [RED if v > 15 else ORANGE if v > 10 else GREEN for v in dept['AttritionRate']]
bars = ax.bar(dept['Department'], dept['AttritionRate'], color=colors, width=0.5, edgecolor='none')
for bar, val in zip(bars, dept['AttritionRate']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f'{val:.1f}%', ha='center', fontsize=11, color=WHITE, fontweight='bold')
ax.axhline(df['Attrition_Flag'].mean()*100, color=GREY, linestyle='--', linewidth=1.2)
ax.text(0.02, df['Attrition_Flag'].mean()*100 + 0.3, 'Avg 16.1%', color=GREY, fontsize=8, transform=ax.get_yaxis_transform())
ax.set_ylim(0, 35)
ax.tick_params(axis='x', colors=WHITE)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_attrition_by_dept.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("  chart_attrition_by_dept.png saved")

# ── CHART 2: Attrition rate by Job Role ──────────────────────
role_sorted = role.sort_values('AttritionRate', ascending=True)
fig, ax = plt.subplots(figsize=(12, 6))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Attrition Rate by Job Role', 'Attrition Rate (%)', '')
colors_r = [RED if v > 20 else ORANGE if v > 15 else GREEN for v in role_sorted['AttritionRate']]
bars = ax.barh(role_sorted['JobRole'], role_sorted['AttritionRate'],
               color=colors_r, height=0.6, edgecolor='none')
for bar, val in zip(bars, role_sorted['AttritionRate']):
    ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
            f'{val:.1f}%', va='center', fontsize=9, color=WHITE, fontweight='bold')
ax.axvline(16.1, color=GREY, linestyle='--', linewidth=1)
ax.text(16.3, -0.5, 'Avg 16.1%', color=GREY, fontsize=8)
ax.tick_params(axis='y', colors=WHITE)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_attrition_by_role.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("  chart_attrition_by_role.png saved")

# ── CHART 3: Overtime impact ──────────────────────────────────
ot = df.groupby('OverTime')['Attrition_Flag'].agg(['mean','count','sum']).reset_index()
ot['AttritionRate'] = (ot['mean'] * 100).round(1)
fig, ax = plt.subplots(figsize=(8, 5))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Overtime Impact on Attrition Rate', '', 'Attrition Rate (%)')
colors_ot = [GREEN, RED]
bars = ax.bar(['No Overtime', 'Overtime'], ot['AttritionRate'], color=colors_ot,
              width=0.4, edgecolor='none')
for bar, val in zip(bars, ot['AttritionRate']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
            f'{val:.1f}%', ha='center', fontsize=14, color=WHITE, fontweight='bold')
ax.set_ylim(0, 40)
ax.tick_params(axis='x', colors=WHITE)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_overtime_impact.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("  chart_overtime_impact.png saved")

# ── CHART 4: Income vs Attrition ─────────────────────────────
inc = df.groupby('IncomeBand', observed=True)['Attrition_Flag'].agg(['mean','count']).reset_index()
inc['AttritionRate'] = (inc['mean'] * 100).round(1)
fig, ax = plt.subplots(figsize=(9, 5))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Attrition Rate by Income Band', '', 'Attrition Rate (%)')
colors_i = [RED, ORANGE, BLUE, GREEN]
bars = ax.bar(inc['IncomeBand'], inc['AttritionRate'], color=colors_i,
              width=0.5, edgecolor='none')
for bar, val, cnt in zip(bars, inc['AttritionRate'], inc['count']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f'{val:.1f}%\n(n={cnt})', ha='center', fontsize=9, color=WHITE, fontweight='bold')
ax.set_ylim(0, 35)
ax.tick_params(axis='x', colors=WHITE)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_income_vs_attrition.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("  chart_income_vs_attrition.png saved")

# ── CHART 5: Satisfaction vs Attrition ───────────────────────
sat = df.groupby('SatisfactionTier')['Attrition_Flag'].agg(['mean','count']).reset_index()
sat['AttritionRate'] = (sat['mean'] * 100).round(1)
sat = sat.sort_values('AttritionRate', ascending=False)
fig, ax = plt.subplots(figsize=(8, 5))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Attrition Rate by Satisfaction Tier', '', 'Attrition Rate (%)')
colors_s = [RED, ORANGE, GREEN]
bars = ax.bar(sat['SatisfactionTier'], sat['AttritionRate'],
              color=colors_s, width=0.4, edgecolor='none')
for bar, val in zip(bars, sat['AttritionRate']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f'{val:.1f}%', ha='center', fontsize=12, color=WHITE, fontweight='bold')
ax.set_ylim(0, 35)
ax.tick_params(axis='x', colors=WHITE)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_satisfaction_vs_attrition.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("  chart_satisfaction_vs_attrition.png saved")

# ── Print key findings ────────────────────────────────────────
print(f"\nKey findings:")
print(f"  Highest attrition dept : {dept.nlargest(1,'AttritionRate')['Department'].values[0]} - {dept.nlargest(1,'AttritionRate')['AttritionRate'].values[0]}%")
print(f"  Highest attrition role : {role.nlargest(1,'AttritionRate')['JobRole'].values[0]} - {role.nlargest(1,'AttritionRate')['AttritionRate'].values[0]}%")
ot_yes = ot[ot['OverTime']=='Yes']['AttritionRate'].values[0]
ot_no  = ot[ot['OverTime']=='No']['AttritionRate'].values[0]
print(f"  Overtime attrition     : {ot_yes}% vs {ot_no}% (no overtime)")
print(f"\n[02] Attrition analysis complete.")
