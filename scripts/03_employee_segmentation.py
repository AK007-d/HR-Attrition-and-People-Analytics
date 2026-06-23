"""
03_employee_segmentation.py
HR Attrition & People Analytics — IBM HR Dataset
--------------------------------------------------
Segments active employees by flight risk using a composite
score across Engagement, Tenure, and Compensation dimensions.

Input  : data/cleaned_hr.csv
Outputs: data/employee_segments.csv
         outputs/chart_risk_segments.png
         outputs/chart_risk_by_dept.png
"""

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUT_DIR  = os.path.join(os.path.dirname(__file__), '..', 'outputs')

BG     = '#0f1117'
PANEL  = '#1a1d27'
GREEN  = '#2ecc71'
RED    = '#e74c3c'
BLUE   = '#3498db'
ORANGE = '#e67e22'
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

# Focus on ACTIVE employees only for risk segmentation
active = df[df['Attrition'] == 'No'].copy()
print(f"Active employees: {len(active):,}")

# ── Composite Risk Score (lower = higher risk) ────────────────
# Component 1: Engagement Risk (40%) — low satisfaction + overtime
#   High satisfaction + no overtime = low risk
active['engagement_score'] = active['SatisfactionScore'] - active['OverTime_Flag'] * 1.5
active['eng_norm'] = (active['engagement_score'] - active['engagement_score'].min()) / \
                     (active['engagement_score'].max() - active['engagement_score'].min())

# Component 2: Tenure Risk (30%) — new employees churn more
active['tenure_norm'] = (active['YearsAtCompany'] - active['YearsAtCompany'].min()) / \
                        (active['YearsAtCompany'].max() - active['YearsAtCompany'].min())

# Component 3: Compensation Risk (30%) — below-role-average income
role_avg_income = df.groupby('JobRole')['MonthlyIncome'].transform('mean')
active['income_vs_role_avg'] = active['MonthlyIncome'] / role_avg_income
active['comp_norm'] = (active['income_vs_role_avg'] - active['income_vs_role_avg'].min()) / \
                      (active['income_vs_role_avg'].max() - active['income_vs_role_avg'].min())

# Composite: higher = more stable (less likely to leave)
active['stability_score'] = (
    active['eng_norm']    * 0.40 +
    active['tenure_norm'] * 0.30 +
    active['comp_norm']   * 0.30
).round(3)

# Risk tier: invert stability
active['risk_score'] = (1 - active['stability_score']).round(3)

def risk_tier(s):
    if s >= 0.70: return 'High Risk'
    if s >= 0.50: return 'Watch'
    if s >= 0.30: return 'Stable'
    return             'Champion'

active['RiskTier'] = active['risk_score'].apply(risk_tier)

# Select key output columns
out_cols = [
    'EmployeeNumber', 'Department', 'JobRole', 'Age', 'Gender',
    'MonthlyIncome', 'YearsAtCompany', 'JobSatisfaction',
    'EnvironmentSatisfaction', 'WorkLifeBalance', 'OverTime',
    'SatisfactionScore', 'TenureBand', 'IncomeBand',
    'stability_score', 'risk_score', 'RiskTier'
]
segments = active[out_cols].copy()
segments.to_csv(f'{DATA_DIR}/employee_segments.csv', index=False)

print("\nRisk Tier Distribution:")
print(segments['RiskTier'].value_counts())
print(f"\nHigh Risk employees  : {(segments['RiskTier']=='High Risk').sum()}")
print(f"Watch employees      : {(segments['RiskTier']=='Watch').sum()}")
print(f"Champion employees   : {(segments['RiskTier']=='Champion').sum()}")

# ── CHART 1: Risk tier distribution ──────────────────────────
tier_counts = segments['RiskTier'].value_counts()
tier_order  = ['High Risk', 'Watch', 'Stable', 'Champion']
tier_colors = [RED, ORANGE, BLUE, GREEN]
tier_vals   = [tier_counts.get(t, 0) for t in tier_order]

fig, ax = plt.subplots(figsize=(10, 6))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Employee Flight Risk Segmentation\n(Active Employees Only)', '', 'Employees')
bars = ax.bar(tier_order, tier_vals, color=tier_colors, width=0.5, edgecolor='none')
for bar, val in zip(bars, tier_vals):
    pct = val / len(segments) * 100
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
            f'{val}\n({pct:.1f}%)', ha='center', fontsize=10, color=WHITE, fontweight='bold')
ax.set_ylim(0, max(tier_vals) * 1.2)
ax.tick_params(axis='x', colors=WHITE)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_risk_segments.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("\n  chart_risk_segments.png saved")

# ── CHART 2: Risk tier by Department ─────────────────────────
dept_risk = segments.groupby(['Department', 'RiskTier']).size().unstack(fill_value=0)
for t in tier_order:
    if t not in dept_risk.columns:
        dept_risk[t] = 0
dept_risk = dept_risk[tier_order]

fig, ax = plt.subplots(figsize=(11, 6))
fig.patch.set_facecolor(BG)
ax.set_facecolor(PANEL)

x = np.arange(len(dept_risk.index))
width = 0.2
for i, (tier, color) in enumerate(zip(tier_order, tier_colors)):
    bars = ax.bar(x + i*width, dept_risk[tier], width, label=tier,
                  color=color, edgecolor='none', alpha=0.9)

ax.set_xticks(x + width * 1.5)
ax.set_xticklabels(dept_risk.index, color=WHITE, fontsize=9)
ax.set_title('Flight Risk Distribution by Department', color=WHITE,
             fontsize=11, fontweight='bold', pad=10)
ax.set_ylabel('Employees', color=GREY, fontsize=9)
ax.tick_params(colors=GREY)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_color('#333')
ax.spines['bottom'].set_color('#333')
ax.grid(axis='y', color='#252535', linewidth=0.8)
ax.legend(facecolor=PANEL, labelcolor=WHITE, fontsize=9)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_risk_by_dept.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("  chart_risk_by_dept.png saved")
print(f"\n[03] Segmentation complete -> data/employee_segments.csv")
