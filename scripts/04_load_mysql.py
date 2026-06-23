"""
04_load_mysql.py
HR Attrition & People Analytics — IBM HR Dataset
--------------------------------------------------
Batch-loads cleaned CSVs into MySQL.
Run AFTER 00_mysql_setup.sql has been executed.

Usage:
    python scripts/04_load_mysql.py \
        --host localhost --user root --password yourpassword
"""

import pandas as pd
import argparse
import os
import sys

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')

def load(host, user, password, database='hr_analytics', port=3306):
    try:
        import mysql.connector
    except ImportError:
        print("Install: pip install mysql-connector-python")
        sys.exit(1)

    print(f"Connecting to MySQL at {host}:{port} ...")
    conn = mysql.connector.connect(
        host=host, user=user, password=password,
        database=database, port=port
    )
    cursor = conn.cursor()
    print("  Connected.\n")

    # ── Load cleaned_hr ───────────────────────────────────────
    print("Loading cleaned_hr ...")
    df = pd.read_csv(f'{DATA_DIR}/cleaned_hr.csv')
    df = df.where(pd.notnull(df), None)
    cursor.execute("TRUNCATE TABLE cleaned_hr")

    cols = ['EmployeeNumber','Age','Attrition','Attrition_Flag',
            'BusinessTravel','DailyRate','Department','DistanceFromHome',
            'Education','EducationField','EnvironmentSatisfaction','Gender',
            'HourlyRate','JobInvolvement','JobLevel','JobRole','JobSatisfaction',
            'MaritalStatus','MonthlyIncome','MonthlyRate','NumCompaniesWorked',
            'OverTime','OverTime_Flag','PercentSalaryHike','PerformanceRating',
            'RelationshipSatisfaction','StockOptionLevel','TotalWorkingYears',
            'TrainingTimesLastYear','WorkLifeBalance','YearsAtCompany',
            'YearsInCurrentRole','YearsSinceLastPromotion','YearsWithCurrManager',
            'TenureBand','IncomeBand','AgeBand','SatisfactionScore','SatisfactionTier']

    sql = f"INSERT INTO cleaned_hr ({','.join(cols)}) VALUES ({','.join(['%s']*len(cols))})"
    rows = [tuple(r) for r in df[cols].itertuples(index=False)]
    cursor.executemany(sql, rows)
    conn.commit()
    print(f"  cleaned_hr: {len(rows):,} rows inserted.\n")

    # ── Load employee_segments ────────────────────────────────
    print("Loading employee_segments ...")
    seg = pd.read_csv(f'{DATA_DIR}/employee_segments.csv')
    seg = seg.where(pd.notnull(seg), None)
    cursor.execute("TRUNCATE TABLE employee_segments")

    seg_cols = ['EmployeeNumber','Department','JobRole','Age','Gender',
                'MonthlyIncome','YearsAtCompany','JobSatisfaction',
                'EnvironmentSatisfaction','WorkLifeBalance','OverTime',
                'SatisfactionScore','TenureBand','IncomeBand',
                'stability_score','risk_score','RiskTier']

    seg_sql = f"INSERT INTO employee_segments ({','.join(seg_cols)}) VALUES ({','.join(['%s']*len(seg_cols))})"
    seg_rows = [tuple(r) for r in seg[seg_cols].itertuples(index=False)]
    cursor.executemany(seg_sql, seg_rows)
    conn.commit()
    print(f"  employee_segments: {len(seg_rows):,} rows inserted.\n")

    cursor.close()
    conn.close()
    print("Done. All data loaded into MySQL.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--host',     default='localhost')
    parser.add_argument('--user',     default='root')
    parser.add_argument('--password', required=True)
    parser.add_argument('--database', default='hr_analytics')
    parser.add_argument('--port',     default=3306, type=int)
    args = parser.parse_args()
    load(args.host, args.user, args.password, args.database, args.port)
