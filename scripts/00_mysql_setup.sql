-- ============================================================
-- 00_mysql_setup.sql
-- HR Attrition & People Analytics — IBM HR Dataset
-- ============================================================
-- Usage: mysql -u root -p < scripts/00_mysql_setup.sql
-- Tested on: MySQL 8.0+
-- ============================================================

CREATE DATABASE IF NOT EXISTS hr_analytics
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE hr_analytics;

DROP TABLE IF EXISTS employee_segments;
DROP TABLE IF EXISTS cleaned_hr;

CREATE TABLE cleaned_hr (
    EmployeeNumber          INT             NOT NULL PRIMARY KEY,
    Age                     TINYINT,
    Attrition               VARCHAR(5)      NOT NULL,
    Attrition_Flag          TINYINT         NOT NULL DEFAULT 0,
    BusinessTravel          VARCHAR(30),
    DailyRate               INT,
    Department              VARCHAR(50),
    DistanceFromHome        TINYINT,
    Education               TINYINT,
    EducationField          VARCHAR(50),
    EnvironmentSatisfaction TINYINT,
    Gender                  VARCHAR(10),
    HourlyRate              INT,
    JobInvolvement          TINYINT,
    JobLevel                TINYINT,
    JobRole                 VARCHAR(50),
    JobSatisfaction         TINYINT,
    MaritalStatus           VARCHAR(15),
    MonthlyIncome           INT,
    MonthlyRate             INT,
    NumCompaniesWorked      TINYINT,
    OverTime                VARCHAR(5),
    OverTime_Flag           TINYINT,
    PercentSalaryHike       TINYINT,
    PerformanceRating       TINYINT,
    RelationshipSatisfaction TINYINT,
    StockOptionLevel        TINYINT,
    TotalWorkingYears       TINYINT,
    TrainingTimesLastYear   TINYINT,
    WorkLifeBalance         TINYINT,
    YearsAtCompany          TINYINT,
    YearsInCurrentRole      TINYINT,
    YearsSinceLastPromotion TINYINT,
    YearsWithCurrManager    TINYINT,
    TenureBand              VARCHAR(25),
    IncomeBand              VARCHAR(15),
    AgeBand                 VARCHAR(15),
    SatisfactionScore       FLOAT,
    SatisfactionTier        VARCHAR(10),

    INDEX idx_dept       (Department),
    INDEX idx_role       (JobRole),
    INDEX idx_attrition  (Attrition_Flag),
    INDEX idx_overtime   (OverTime_Flag),
    INDEX idx_tenure     (TenureBand),
    INDEX idx_income     (IncomeBand)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE employee_segments (
    EmployeeNumber  INT             NOT NULL PRIMARY KEY,
    Department      VARCHAR(50),
    JobRole         VARCHAR(50),
    Age             TINYINT,
    Gender          VARCHAR(10),
    MonthlyIncome   INT,
    YearsAtCompany  TINYINT,
    JobSatisfaction TINYINT,
    EnvironmentSatisfaction TINYINT,
    WorkLifeBalance TINYINT,
    OverTime        VARCHAR(5),
    SatisfactionScore FLOAT,
    TenureBand      VARCHAR(25),
    IncomeBand      VARCHAR(15),
    stability_score FLOAT,
    risk_score      FLOAT,
    RiskTier        VARCHAR(15),

    INDEX idx_tier  (RiskTier),
    INDEX idx_dept  (Department),
    INDEX idx_role  (JobRole)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

SELECT 'Schema created successfully.' AS Status;
