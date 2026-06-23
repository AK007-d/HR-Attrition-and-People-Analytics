"""
05_run_analytics.py
HR Attrition & People Analytics — IBM HR Dataset
--------------------------------------------------
Executes all 7 MySQL analytical queries using SQLite.
Exports results to outputs/q*.csv for Power BI import.

Input  : data/cleaned_hr.csv, data/employee_segments.csv
Outputs: outputs/q1_attrition_by_role.csv ... q7_dept_scorecard.csv
"""

import pandas as pd
import sqlite3
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUT_DIR  = os.path.join(os.path.dirname(__file__), '..', 'outputs')
os.makedirs(OUT_DIR, exist_ok=True)

print("Loading data ...")
conn = sqlite3.connect(':memory:')
df   = pd.read_csv(f'{DATA_DIR}/cleaned_hr.csv')
seg  = pd.read_csv(f'{DATA_DIR}/employee_segments.csv')
df.to_sql('cleaned_hr',        conn, if_exists='replace', index=False)
seg.to_sql('employee_segments',conn, if_exists='replace', index=False)
print(f"  cleaned_hr        : {len(df):,} rows")
print(f"  employee_segments : {len(seg):,} rows\n")

def run(name, description, sql):
    print(f"Running {name}: {description}")
    result = pd.read_sql_query(sql, conn)
    result.to_csv(f'{OUT_DIR}/{name}.csv', index=False)
    print(result.head(4).to_string(index=False))
    print()
    return result

# ── Q1: Attrition by Department and Job Role ──────────────────
run('q1_attrition_by_role', 'Attrition Rate by Department and Job Role', """
    WITH role_attrition AS (
        SELECT
            Department,
            JobRole,
            COUNT(*)                                                AS Total,
            SUM(Attrition_Flag)                                     AS Churned,
            ROUND(SUM(Attrition_Flag) * 100.0 / COUNT(*), 1)       AS AttritionRate,
            ROUND(AVG(MonthlyIncome), 0)                            AS AvgIncome,
            ROUND(AVG(YearsAtCompany), 1)                           AS AvgTenure,
            ROUND(AVG(SatisfactionScore), 2)                        AS AvgSatisfaction,
            ROUND(AVG(OverTime_Flag) * 100, 1)                      AS OvertimePct
        FROM cleaned_hr
        GROUP BY Department, JobRole
    )
    SELECT
        Department,
        JobRole,
        Total,
        Churned,
        AttritionRate,
        AvgIncome,
        AvgTenure,
        AvgSatisfaction,
        OvertimePct,
        RANK() OVER (
            PARTITION BY Department
            ORDER BY AttritionRate DESC
        ) AS RiskRankWithinDept
    FROM role_attrition
    ORDER BY AttritionRate DESC
""")

# ── Q2: Income vs Attrition Benchmarking ─────────────────────
run('q2_income_vs_attrition', 'Income vs Attrition Role-Level Benchmarking', """
    WITH income_analysis AS (
        SELECT
            JobRole, Department, Attrition, MonthlyIncome,
            AVG(MonthlyIncome) OVER (PARTITION BY JobRole)      AS RoleAvgIncome,
            AVG(MonthlyIncome) OVER (PARTITION BY Department)   AS DeptAvgIncome,
            PERCENT_RANK() OVER (
                PARTITION BY JobRole
                ORDER BY MonthlyIncome
            ) AS IncomePercentile
        FROM cleaned_hr
    )
    SELECT
        JobRole,
        Department,
        Attrition,
        ROUND(AVG(MonthlyIncome), 0)                            AS AvgIncome,
        ROUND(AVG(RoleAvgIncome), 0)                            AS RoleAvgIncome,
        ROUND(AVG(MonthlyIncome) - AVG(RoleAvgIncome), 0)       AS IncomeVsRoleAvg,
        COUNT(*)                                                AS Employees,
        ROUND(AVG(IncomePercentile) * 100, 1)                   AS AvgIncomePercentile
    FROM income_analysis
    GROUP BY JobRole, Department, Attrition
    ORDER BY JobRole, Attrition
""")

# ── Q3: Overtime Impact by Department ────────────────────────
run('q3_overtime_impact', 'Overtime Impact on Attrition by Department', """
    SELECT
        Department,
        COUNT(*)                                                        AS Total_Employees,
        SUM(OverTime_Flag)                                              AS Overtime_Workers,
        ROUND(SUM(OverTime_Flag) * 100.0 / COUNT(*), 1)                AS Overtime_Pct,
        ROUND(
            SUM(CASE WHEN OverTime_Flag = 1 THEN Attrition_Flag ELSE 0 END)
            * 100.0 /
            NULLIF(SUM(OverTime_Flag), 0)
        , 1)                                                            AS Attrition_With_OT,
        ROUND(
            SUM(CASE WHEN OverTime_Flag = 0 THEN Attrition_Flag ELSE 0 END)
            * 100.0 /
            NULLIF(SUM(CASE WHEN OverTime_Flag = 0 THEN 1 ELSE 0 END), 0)
        , 1)                                                            AS Attrition_Without_OT,
        ROUND(AVG(CASE WHEN OverTime_Flag = 1 THEN SatisfactionScore END), 2) AS AvgSat_OT,
        ROUND(AVG(CASE WHEN OverTime_Flag = 0 THEN SatisfactionScore END), 2) AS AvgSat_No_OT
    FROM cleaned_hr
    GROUP BY Department
    ORDER BY Attrition_With_OT DESC
""")

# ── Q4: Satisfaction Quartile vs Attrition ────────────────────
run('q4_satisfaction_quartile', 'Satisfaction Score vs Attrition by Quartile', """
    WITH sat_quartiles AS (
        SELECT
            EmployeeNumber, Attrition_Flag, SatisfactionScore,
            JobRole, Department, MonthlyIncome,
            NTILE(4) OVER (ORDER BY SatisfactionScore) AS SatQuartile
        FROM cleaned_hr
    )
    SELECT
        SatQuartile,
        ROUND(MIN(SatisfactionScore), 2)                AS MinSat,
        ROUND(MAX(SatisfactionScore), 2)                AS MaxSat,
        COUNT(*)                                        AS Total,
        SUM(Attrition_Flag)                             AS Churned,
        ROUND(SUM(Attrition_Flag) * 100.0 / COUNT(*), 1) AS AttritionRate,
        ROUND(AVG(MonthlyIncome), 0)                    AS AvgIncome,
        RANK() OVER (ORDER BY SUM(Attrition_Flag) * 1.0 / COUNT(*) DESC) AS RiskRank
    FROM sat_quartiles
    GROUP BY SatQuartile
    ORDER BY SatQuartile
""")

# ── Q5: High Risk Employee Profile ───────────────────────────
run('q5_high_risk_employees', 'Top 30 High Risk Active Employees', """
    SELECT
        e.EmployeeNumber,
        e.Department,
        e.JobRole,
        e.Age,
        e.Gender,
        e.MonthlyIncome,
        e.YearsAtCompany,
        e.OverTime,
        ROUND(e.SatisfactionScore, 2) AS SatisfactionScore,
        e.RiskTier,
        ROUND(e.risk_score, 3)        AS RiskScore,
        RANK() OVER (ORDER BY e.risk_score DESC) AS RiskRank,
        RANK() OVER (
            PARTITION BY e.Department
            ORDER BY e.risk_score DESC
        )                             AS RiskRankInDept
    FROM employee_segments e
    WHERE e.RiskTier = 'High Risk'
    ORDER BY e.risk_score DESC
    LIMIT 30
""")

# ── Q6: Tenure Band Attrition Heatmap ────────────────────────
run('q6_tenure_attrition', 'Attrition Rate by Tenure Band and Department', """
    SELECT
        TenureBand,
        COUNT(*)                                                    AS Total,
        SUM(Attrition_Flag)                                         AS Churned,
        ROUND(SUM(Attrition_Flag) * 100.0 / COUNT(*), 1)           AS AttritionRate,
        ROUND(
            SUM(CASE WHEN Department = 'Sales' THEN Attrition_Flag ELSE 0 END)
            * 100.0 /
            NULLIF(SUM(CASE WHEN Department = 'Sales' THEN 1 ELSE 0 END), 0)
        , 1)                                                        AS Sales_AttrRate,
        ROUND(
            SUM(CASE WHEN Department = 'Research & Development' THEN Attrition_Flag ELSE 0 END)
            * 100.0 /
            NULLIF(SUM(CASE WHEN Department = 'Research & Development' THEN 1 ELSE 0 END), 0)
        , 1)                                                        AS RnD_AttrRate,
        ROUND(
            SUM(CASE WHEN Department = 'Human Resources' THEN Attrition_Flag ELSE 0 END)
            * 100.0 /
            NULLIF(SUM(CASE WHEN Department = 'Human Resources' THEN 1 ELSE 0 END), 0)
        , 1)                                                        AS HR_AttrRate,
        ROUND(AVG(MonthlyIncome), 0)                                AS AvgIncome,
        ROUND(AVG(SatisfactionScore), 2)                            AS AvgSatisfaction
    FROM cleaned_hr
    GROUP BY TenureBand
    ORDER BY TenureBand
""")

# ── Q7: Department KPI Scorecard ─────────────────────────────
run('q7_dept_scorecard', 'Department KPI Scorecard', """
    WITH dept_kpis AS (
        SELECT
            Department,
            COUNT(*)                                                AS Total_Employees,
            SUM(Attrition_Flag)                                     AS Total_Churned,
            ROUND(SUM(Attrition_Flag) * 100.0 / COUNT(*), 1)       AS Attrition_Rate,
            ROUND(AVG(MonthlyIncome), 0)                            AS Avg_Income,
            ROUND(AVG(SatisfactionScore), 2)                        AS Avg_Satisfaction,
            ROUND(AVG(OverTime_Flag) * 100, 1)                      AS Overtime_Pct,
            ROUND(AVG(YearsAtCompany), 1)                           AS Avg_Tenure,
            ROUND(AVG(PerformanceRating), 2)                        AS Avg_Performance,
            ROUND(AVG(TrainingTimesLastYear), 1)                    AS Avg_Training_Sessions
        FROM cleaned_hr
        GROUP BY Department
    )
    SELECT
        Department,
        Total_Employees,
        Total_Churned,
        Attrition_Rate,
        Avg_Income,
        Avg_Satisfaction,
        Overtime_Pct,
        Avg_Tenure,
        Avg_Performance,
        Avg_Training_Sessions,
        ROUND(Total_Employees * 100.0 / SUM(Total_Employees) OVER (), 1) AS HeadcountShare_Pct,
        RANK() OVER (ORDER BY Attrition_Rate DESC)                        AS AttritionRisk_Rank,
        RANK() OVER (ORDER BY Avg_Satisfaction DESC)                      AS Satisfaction_Rank,
        RANK() OVER (ORDER BY Avg_Income DESC)                            AS Income_Rank
    FROM dept_kpis
    ORDER BY Attrition_Rate DESC
""")

conn.close()
print("[05] All 7 queries complete. Results exported to outputs/")
