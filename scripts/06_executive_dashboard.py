"""
06_executive_dashboard.py
HR Attrition & People Analytics — IBM HR Dataset
--------------------------------------------------
Generates individual chart exports for Power BI and presentation use.

Input  : outputs/q*.csv, data/*.csv
Outputs: outputs/chart_*.png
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

q1  = pd.read_csv(f'{OUT_DIR}/q1_attrition_by_role.csv')
q3  = pd.read_csv(f'{OUT_DIR}/q3_overtime_impact.csv')
q4  = pd.read_csv(f'{OUT_DIR}/q4_satisfaction_quartile.csv')
q6  = pd.read_csv(f'{OUT_DIR}/q6_tenure_attrition.csv')
q7  = pd.read_csv(f'{OUT_DIR}/q7_dept_scorecard.csv')
seg = pd.read_csv(f'{DATA_DIR}/employee_segments.csv')

# ── CHART: Attrition by Role (sorted) ────────────────────────
role_avg = q1.groupby('JobRole')['AttritionRate'].mean().reset_index().sort_values('AttritionRate')
fig, ax = plt.subplots(figsize=(12, 6))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Attrition Rate by Job Role', 'Attrition Rate (%)', '')
colors = [RED if v > 25 else ORANGE if v > 15 else GREEN for v in role_avg['AttritionRate']]
bars = ax.barh(role_avg['JobRole'], role_avg['AttritionRate'],
               color=colors, height=0.6, edgecolor='none')
for bar, val in zip(bars, role_avg['AttritionRate']):
    ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
            f'{val:.1f}%', va='center', fontsize=9, color=WHITE, fontweight='bold')
ax.axvline(16.1, color=GREY, linestyle='--', linewidth=1)
ax.tick_params(axis='y', colors=WHITE)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_role_attrition.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("chart_role_attrition.png saved")

# ── CHART: Overtime impact grouped bar ───────────────────────
fig, ax = plt.subplots(figsize=(10, 5))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Overtime vs Attrition Rate by Department', '', 'Attrition Rate (%)')
x = np.arange(len(q3))
w = 0.35
bars1 = ax.bar(x - w/2, q3['Attrition_With_OT'],    w, color=RED,   label='With Overtime',    edgecolor='none')
bars2 = ax.bar(x + w/2, q3['Attrition_Without_OT'], w, color=GREEN, label='Without Overtime', edgecolor='none')
for bar, val in zip(bars1, q3['Attrition_With_OT']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
            f'{val:.1f}%', ha='center', fontsize=9, color=WHITE, fontweight='bold')
for bar, val in zip(bars2, q3['Attrition_Without_OT']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
            f'{val:.1f}%', ha='center', fontsize=9, color=WHITE, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(q3['Department'], color=WHITE, fontsize=9)
ax.legend(facecolor=PANEL, labelcolor=WHITE, fontsize=9)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_overtime_by_dept.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("chart_overtime_by_dept.png saved")

# ── CHART: Satisfaction quartile vs attrition ─────────────────
fig, ax = plt.subplots(figsize=(9, 5))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Attrition Rate by Satisfaction Quartile\n(Q1=Lowest, Q4=Highest Satisfaction)',
          'Satisfaction Quartile', 'Attrition Rate (%)')
colors_q = [RED, ORANGE, BLUE, GREEN]
bars = ax.bar([f'Q{int(q)} ({lo:.1f}-{hi:.1f})' for q, lo, hi in
               zip(q4['SatQuartile'], q4['MinSat'], q4['MaxSat'])],
              q4['AttritionRate'], color=colors_q, width=0.5, edgecolor='none')
for bar, val in zip(bars, q4['AttritionRate']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f'{val:.1f}%', ha='center', fontsize=10, color=WHITE, fontweight='bold')
ax.set_ylim(0, 35)
ax.tick_params(axis='x', colors=WHITE, labelsize=8)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_satisfaction_quartile.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("chart_satisfaction_quartile.png saved")

# ── CHART: Tenure band attrition heatmap ─────────────────────
fig, ax = plt.subplots(figsize=(11, 5))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Attrition Rate by Tenure Band', '', 'Attrition Rate (%)')
colors_t = [RED if v > 20 else ORANGE if v > 15 else GREEN for v in q6['AttritionRate']]
bars = ax.bar(q6['TenureBand'], q6['AttritionRate'], color=colors_t, width=0.5, edgecolor='none')
for bar, val in zip(bars, q6['AttritionRate']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f'{val:.1f}%', ha='center', fontsize=10, color=WHITE, fontweight='bold')
ax.set_ylim(0, 40)
ax.tick_params(axis='x', colors=WHITE, labelsize=8)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_tenure_attrition.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("chart_tenure_attrition.png saved")

# ── CHART: Risk segment distribution ─────────────────────────
tier_order  = ['High Risk', 'Watch', 'Stable', 'Champion']
tier_colors = [RED, ORANGE, BLUE, GREEN]
tier_counts = seg['RiskTier'].value_counts()
tier_vals   = [tier_counts.get(t, 0) for t in tier_order]

fig, ax = plt.subplots(figsize=(10, 5))
fig.patch.set_facecolor(BG)
styled_ax(ax, 'Active Employee Flight Risk Distribution', '', 'Employees')
bars = ax.bar(tier_order, tier_vals, color=tier_colors, width=0.5, edgecolor='none')
for bar, val in zip(bars, tier_vals):
    pct = val / len(seg) * 100
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
            f'{val}\n({pct:.1f}%)', ha='center', fontsize=10, color=WHITE, fontweight='bold')
ax.set_ylim(0, max(tier_vals) * 1.2)
ax.tick_params(axis='x', colors=WHITE)
plt.tight_layout()
plt.savefig(f'{OUT_DIR}/chart_risk_distribution.png', dpi=150, bbox_inches='tight', facecolor=BG)
plt.close()
print("chart_risk_distribution.png saved")

print(f"\n[06] All charts complete -> outputs/")
