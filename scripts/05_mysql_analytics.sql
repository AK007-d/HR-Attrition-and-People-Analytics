-- ============================================================
-- 05_mysql_analytics.sql
-- HR Attrition & People Analytics — IBM HR Dataset
-- ============================================================
-- 7 business-critical queries covering:
--   Q1  Attrition Rate by Department and Job Role
--   Q2  Income vs Attrition — Role-Level Benchmarking
--   Q3  Overtime Impact on Attrition by Department
--   Q4  Satisfaction Score vs Attrition — Quartile Analysis
--   Q5  High Risk Employee Profile Identification
--   Q6  Tenure Band Attrition Heatmap
--   Q7  Department KPI Scorecard
--
-- Syntax : MySQL 8.0+
-- Usage  : mysql -u root -p hr_analytics < scripts/05_mysql_analytics.sql
-- ============================================================

USE hr_analytics;

-- ════════════════════════════════════════════════════════════
-- Q1: Attrition Rate by Department and Job Role
-- Window: RANK() on attrition rate within department
-- ════════════════════════════════════════════════════════════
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
ORDER BY AttritionRate DESC;


-- ════════════════════════════════════════════════════════════
-- Q2: Income vs Attrition — Role-Level Benchmarking
-- Window: AVG() OVER(PARTITION BY JobRole) for role avg
--         PERCENT_RANK() for income positioning
-- ════════════════════════════════════════════════════════════
WITH income_analysis AS (
    SELECT
        JobRole,
        Department,
        Attrition,
        MonthlyIncome,
        AVG(MonthlyIncome) OVER (PARTITION BY JobRole)          AS RoleAvgIncome,
        AVG(MonthlyIncome) OVER (PARTITION BY Department)       AS DeptAvgIncome,
        PERCENT_RANK() OVER (
            PARTITION BY JobRole
            ORDER BY MonthlyIncome
        )                                                       AS IncomePercentile
    FROM cleaned_hr
)
SELECT
    JobRole,
    Department,
    Attrition,
    ROUND(AVG(MonthlyIncome), 0)                                AS AvgIncome,
    ROUND(AVG(RoleAvgIncome), 0)                                AS RoleAvgIncome,
    ROUND(AVG(DeptAvgIncome), 0)                                AS DeptAvgIncome,
    ROUND(AVG(MonthlyIncome) - AVG(RoleAvgIncome), 0)           AS IncomeVsRoleAvg,
    COUNT(*)                                                    AS Employees,
    ROUND(AVG(IncomePercentile) * 100, 1)                       AS AvgIncomePercentile
FROM income_analysis
GROUP BY JobRole, Department, Attrition
ORDER BY JobRole, Attrition;


-- ════════════════════════════════════════════════════════════
-- Q3: Overtime Impact on Attrition by Department
-- Window: Conditional aggregation for pivot
-- ════════════════════════════════════════════════════════════
SELECT
    Department,
    COUNT(*)                                                        AS Total_Employees,
    SUM(OverTime_Flag)                                              AS Overtime_Workers,
    ROUND(SUM(OverTime_Flag) * 100.0 / COUNT(*), 1)                AS Overtime_Pct,
    ROUND(
        SUM(CASE WHEN OverTime_Flag = 1 THEN Attrition_Flag END)
        * 100.0 /
        NULLIF(SUM(OverTime_Flag), 0)
    , 1)                                                            AS Attrition_With_OT,
    ROUND(
        SUM(CASE WHEN OverTime_Flag = 0 THEN Attrition_Flag END)
        * 100.0 /
        NULLIF(SUM(CASE WHEN OverTime_Flag = 0 THEN 1 END), 0)
    , 1)                                                            AS Attrition_Without_OT,
    ROUND(AVG(CASE WHEN OverTime_Flag = 1 THEN SatisfactionScore END), 2) AS AvgSat_OT,
    ROUND(AVG(CASE WHEN OverTime_Flag = 0 THEN SatisfactionScore END), 2) AS AvgSat_No_OT
FROM cleaned_hr
GROUP BY Department
ORDER BY Attrition_With_OT DESC;


-- ════════════════════════════════════════════════════════════
-- Q4: Satisfaction Score vs Attrition — Quartile Analysis
-- Window: NTILE(4) to create satisfaction quartiles
-- ════════════════════════════════════════════════════════════
WITH sat_quartiles AS (
    SELECT
        EmployeeNumber,
        Attrition_Flag,
        SatisfactionScore,
        JobRole,
        Department,
        MonthlyIncome,
        NTILE(4) OVER (ORDER BY SatisfactionScore)  AS SatQuartile
    FROM cleaned_hr
)
SELECT
    SatQuartile,
    ROUND(MIN(SatisfactionScore), 2)                AS MinSat,
    ROUND(MAX(SatisfactionScore), 2)                AS MaxSat,
    COUNT(*)                                        AS Total,
    SUM(Attrition_Flag)                             AS Churned,
    ROUND(SUM(Attrition_Flag) * 100.0
          / COUNT(*), 1)                            AS AttritionRate,
    ROUND(AVG(MonthlyIncome), 0)                    AS AvgIncome,
    RANK() OVER (ORDER BY SUM(Attrition_Flag)
                 * 1.0 / COUNT(*) DESC)             AS RiskRank
FROM sat_quartiles
GROUP BY SatQuartile
ORDER BY SatQuartile;


-- ════════════════════════════════════════════════════════════
-- Q5: High Risk Active Employee Profile Identification
-- Window: RANK() on risk score for priority ordering
-- ════════════════════════════════════════════════════════════
SELECT
    e.EmployeeNumber,
    e.Department,
    e.JobRole,
    e.Age,
    e.Gender,
    e.MonthlyIncome,
    e.YearsAtCompany,
    e.OverTime,
    e.SatisfactionScore,
    e.RiskTier,
    ROUND(e.risk_score, 3)                          AS RiskScore,
    RANK() OVER (ORDER BY e.risk_score DESC)        AS RiskRank,
    RANK() OVER (
        PARTITION BY e.Department
        ORDER BY e.risk_score DESC
    )                                               AS RiskRankInDept
FROM employee_segments e
WHERE e.RiskTier = 'High Risk'
ORDER BY e.risk_score DESC
LIMIT 30;


-- ════════════════════════════════════════════════════════════
-- Q6: Tenure Band Attrition Heatmap
-- Conditional aggregation: Tenure x Department
-- ════════════════════════════════════════════════════════════
SELECT
    TenureBand,
    COUNT(*)                                                    AS Total,
    SUM(Attrition_Flag)                                         AS Churned,
    ROUND(SUM(Attrition_Flag) * 100.0 / COUNT(*), 1)           AS AttritionRate,
    ROUND(
        SUM(CASE WHEN Department = 'Sales'
                 THEN Attrition_Flag END)
        * 100.0 /
        NULLIF(SUM(CASE WHEN Department = 'Sales' THEN 1 END), 0)
    , 1)                                                        AS Sales_AttrRate,
    ROUND(
        SUM(CASE WHEN Department = 'Research & Development'
                 THEN Attrition_Flag END)
        * 100.0 /
        NULLIF(SUM(CASE WHEN Department = 'Research & Development'
                        THEN 1 END), 0)
    , 1)                                                        AS RnD_AttrRate,
    ROUND(
        SUM(CASE WHEN Department = 'Human Resources'
                 THEN Attrition_Flag END)
        * 100.0 /
        NULLIF(SUM(CASE WHEN Department = 'Human Resources'
                        THEN 1 END), 0)
    , 1)                                                        AS HR_AttrRate,
    ROUND(AVG(MonthlyIncome), 0)                                AS AvgIncome,
    ROUND(AVG(SatisfactionScore), 2)                            AS AvgSatisfaction
FROM cleaned_hr
GROUP BY TenureBand
ORDER BY TenureBand;


-- ════════════════════════════════════════════════════════════
-- Q7: Department KPI Scorecard
-- Window: SUM() OVER() for org-wide benchmarking
--         RANK() for department ranking on each KPI
-- ════════════════════════════════════════════════════════════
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
    ROUND(
        Total_Employees * 100.0
        / SUM(Total_Employees) OVER ()
    , 1)                                                        AS HeadcountShare_Pct,
    RANK() OVER (ORDER BY Attrition_Rate DESC)                  AS AttritionRisk_Rank,
    RANK() OVER (ORDER BY Avg_Satisfaction DESC)                AS Satisfaction_Rank,
    RANK() OVER (ORDER BY Avg_Income DESC)                      AS Income_Rank
FROM dept_kpis
ORDER BY Attrition_Rate DESC;
