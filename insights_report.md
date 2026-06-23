# EXECUTIVE STRATEGIC REPORT: HR ATTRITION & PEOPLE ANALYTICS
**Project Title:** HR Attrition & People Analytics: Flight Risk Segmentation, Attrition Driver Analysis & Department KPI Scorecard
**Dataset:** IBM HR Analytics Employee Attrition  |  **Analysis Framework:** Attrition Analysis · Risk Segmentation · Income Benchmarking · KPI Scorecard

---

## 1. Executive Summary

An end-to-end people analytics pipeline was executed across IBM HR data covering 1,470 employees across 3 departments and 9 job roles. The pipeline identified key attrition drivers, segmented active employees by flight risk, and produced a department-level KPI scorecard to support data-backed HR decision-making.

| KPI | Value |
|-----|-------|
| Total Employees | 1,470 |
| Overall Attrition Rate | 16.1% |
| Total Employees Churned | 237 |
| Active Employees | 1,233 |
| Avg Monthly Income | $6,503 |
| Avg Satisfaction Score | 2.73 / 4.0 |
| Overtime Workers | 416 (28.3%) |
| Departments | 3 |
| Job Roles | 9 |
| MySQL Queries Executed | 7 |

---

## 2. Attrition by Department

| Department | Total | Churned | Attrition Rate |
|------------|-------|---------|----------------|
| Sales | 446 | 92 | 20.6% |
| Human Resources | 63 | 12 | 19.0% |
| Research & Development | 961 | 133 | 13.8% |

**Key pattern:** Sales and HR carry attrition rates above the organisational average of 16.1%. R&D — the largest department at 65% of headcount — is the most stable. The concentration of high-attrition roles in Sales (Sales Representative: 39.8%, Sales Executive: 17.5%) drives the department's overall rate.

---

## 3. Attrition by Job Role

| Job Role | Attrition Rate | Avg Monthly Income | Overtime % |
|----------|---------------|-------------------|------------|
| Sales Representative | 39.8% | $2,626 | 28.9% |
| Laboratory Technician | 23.9% | $3,237 | 23.9% |
| Human Resources | 23.1% | $4,236 | 25.0% |
| Sales Executive | 17.5% | $6,924 | 28.8% |
| Research Scientist | 16.1% | $3,240 | 33.2% |
| Manager | 5.1% | $17,201 | 21.4% |
| Research Director | 2.5% | $15,947 | 17.5% |

**Critical finding:** Sales Representative carries a 39.8% attrition rate — nearly 2.5x the organisational average — combined with the lowest average monthly income ($2,626) of any role. This combination of high workload, high overtime, and low compensation is the primary driver of attrition in the organisation.

---

## 4. Overtime Impact on Attrition

| Status | Attrition Rate | Employees |
|--------|---------------|-----------|
| With Overtime | 30.5% | 416 |
| Without Overtime | 10.4% | 1,054 |

**Key finding:** Employees working overtime are 3x more likely to leave than those who do not. 127 of the 237 churned employees (53.6%) were overtime workers. Overtime appears to be the single strongest binary predictor of attrition across all departments. R&D shows the highest overtime rate among churned employees (Research Scientists: 33.2% overtime rate), suggesting that technical roles with high overtime demands carry disproportionate flight risk.

---

## 5. Satisfaction vs Attrition — Quartile Analysis

| Satisfaction Quartile | Score Range | Attrition Rate | Total |
|----------------------|-------------|----------------|-------|
| Q1 (Lowest) | 1.00 - 2.50 | 25.0% | 368 |
| Q2 | 2.50 - 2.75 | 14.9% | 368 |
| Q3 | 2.75 - 3.00 | 13.9% | 367 |
| Q4 (Highest) | 3.00 - 4.00 | 10.6% | 367 |

**Key finding:** Attrition rate in the lowest satisfaction quartile (25.0%) is 2.4x higher than in the highest quartile (10.6%). The drop from Q1 to Q2 is the sharpest — moving an employee from low to medium satisfaction reduces attrition risk by 10 percentage points. Satisfaction is a leading indicator of attrition, making real-time satisfaction tracking a high-value preventive tool.

---

## 6. Tenure Band Attrition Analysis

| Tenure Band | Overall | Sales | R&D |
|-------------|---------|-------|-----|
| New (0-1 yrs) | 34.9% | 39.3% | 31.5% |
| Early (2-3 yrs) | 18.4% | 28.6% | 13.0% |
| Mid (4-7 yrs) | 12.7% | 15.9% | 11.3% |
| Senior (8-15 yrs) | 10.8% | 14.1% | 9.5% |
| Veteran (15+ yrs) | 9.4% | 14.6% | 6.7% |

**Key finding:** New employees (0-1 years) carry a 34.9% attrition rate — more than double the organisational average. Sales is the worst environment for new employees at 39.3%. Attrition falls consistently with tenure, confirming that the first 12-24 months are the highest-risk window for employee loss. Onboarding quality and early career experience are critical levers for retention.

---

## 7. Employee Flight Risk Segmentation

| Tier | Active Employees | Share |
|------|-----------------|-------|
| High Risk | 264 | 21.4% |
| Watch | 839 | 68.0% |
| Stable | 128 | 10.4% |
| Champion | 2 | 0.2% |

**Risk score methodology:** Composite score across Engagement (40%), Tenure (30%), and Compensation relative to role average (30%). High Risk = employees combining low satisfaction, overtime exposure, and below-role-average income.

**High Risk department breakdown:**
- Research & Development: 186 employees (70.5% of High Risk pool)
- Sales: 70 employees (26.5% of High Risk pool)
- Human Resources: 8 employees (3.0% of High Risk pool)

Despite R&D having the lowest attrition rate, it contains the most High Risk active employees in absolute terms — due to its large headcount and high overtime exposure among Research Scientists.

---

## 8. Department KPI Scorecard

| Department | Attrition Rate | Avg Income | Avg Satisfaction | Overtime % | Avg Tenure |
|------------|---------------|-----------|-----------------|------------|------------|
| Sales | 20.6% | $6,959 | 2.74 | 28.7% | 7.3 yrs |
| Human Resources | 19.0% | $6,655 | 2.77 | 27.0% | 7.2 yrs |
| R&D | 13.8% | $6,281 | 2.73 | 28.2% | 6.9 yrs |

**Counterintuitive finding:** R&D has the lowest average income of the three departments yet the lowest attrition rate. This suggests that factors beyond compensation — career development, job involvement, and the nature of technical work — drive retention in R&D more than salary alone.

---

## 9. Strategic Recommendations

### Rec 1 — Sales Representative Compensation and Role Redesign
Redesign the Sales Representative role structure with a higher base salary floor and reduced overtime dependency. At $2,626 average monthly income with a 39.8% attrition rate, the current model is unsustainable — replacing each churned Sales Representative costs approximately 50-150% of annual salary in recruiting and productivity loss.

### Rec 2 — Overtime Policy and Monitoring Framework
Implement a 20-hour monthly overtime cap with mandatory manager approval for exceptions. Introduce a real-time overtime monitoring dashboard flagging any employee exceeding 15 hours of overtime in a given month for a manager check-in. Reducing overtime by 30% across the organisation is projected to reduce overall attrition from 16.1% to approximately 13%.

### Rec 3 — New Employee 90-Day Retention Programme
New employees (0-1 years) churn at 34.9%. Launch a structured 90-day onboarding programme with assigned mentors, 30/60/90-day check-ins, and a satisfaction pulse survey at day 45. Target reducing new employee attrition from 34.9% to below 25% within 12 months.

### Rec 4 — Satisfaction Score Early Warning System
Q1 satisfaction employees churn at 25.0% vs 10.6% for Q4. Deploy a quarterly satisfaction pulse survey across all 1,470 employees and flag any employee dropping into Q1 satisfaction range for immediate manager intervention. Automate alerts when any employee's composite satisfaction score falls below 2.5.

### Rec 5 — High Risk Employee Retention Intervention
264 active employees are classified as High Risk. Prioritise the top 50 by risk score for immediate manager review. Focus on the 70 High Risk Sales employees — their combination of low income, high overtime, and low satisfaction makes them the most likely to leave in the next 90 days.

---

## 10. Projected Impact Matrix

| Recommendation | Target | Expected Outcome |
|---------------|--------|-----------------|
| Sales Rep Redesign | 83 Sales Reps (39.8% attrition) | Attrition from 39.8% to below 25% |
| Overtime Cap | 416 overtime workers | Overall attrition from 16.1% to ~13% |
| 90-Day Onboarding | 215 new employees (34.9% attrition) | New employee attrition to below 25% |
| Satisfaction Early Warning | Q1 satisfaction employees (n=368) | Q1 attrition from 25.0% to below 18% |
| High Risk Intervention | 264 High Risk active employees | Retain top 50 priority employees |

---

## 11. Next Steps

1. **Week 1-2:** Identify top 50 High Risk employees by risk score for manager review
2. **Week 2-3:** Design Sales Representative compensation restructuring proposal
3. **Month 1:** Deploy overtime monitoring dashboard with 15-hour monthly alert threshold
4. **Month 1-2:** Launch 90-day structured onboarding programme for new employees
5. **Month 2:** Roll out quarterly satisfaction pulse survey across all departments
6. **Ongoing:** Re-run risk segmentation monthly; track High Risk tier migration

---

*Dashboard: `outputs/power_bi_dashboard.png`*
*Full SQL Query Suite: `scripts/05_mysql_analytics.sql`*
*Pipeline: Attrition Analysis · Risk Segmentation · Income Benchmarking · KPI Scorecard*
*Dataset: IBM HR Analytics Employee Attrition — IBM (2015). Kaggle. https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset · Open Data*
