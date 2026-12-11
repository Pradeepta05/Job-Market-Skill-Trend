"""Run:  python test_project.py   (builds the DB, checks skill extraction accuracy and analytics correctness)"""
import pandas as pd
from skills import extract_skills
import etl, analytics as an

LABELLED = [  # (text, expected skills) - manually labelled
    ("Experience with Postgres and Python required.", {"PostgreSQL", "Python"}),
    ("Build ETL data pipelines using PySpark on AWS.", {"ETL", "Spark", "AWS"}),
    ("Dashboards in Power BI or Tableau; strong Excel.", {"Power BI", "Tableau", "Excel"}),
    ("Know C++ and Node.js, version control with GitHub.", {"C++", "JavaScript", "Git"}),
    ("Deep learning with PyTorch, deploy on k8s using Docker.", {"Deep Learning", "PyTorch", "Kubernetes", "Docker"}),
    ("Great communication and teamwork.", set()),
    ("Skills: SQL, R, statistics.", {"SQL", "R", "Statistics"}),
    ("We love Javascript but not Java.", {"JavaScript", "Java"}),
]

def test_extraction():
    tp = fp = fn = 0
    for text, exp in LABELLED:
        got = set(extract_skills(text)); tp += len(got & exp); fp += len(got - exp); fn += len(exp - got)
        assert got == exp, f"{text!r}: got {got}, expected {exp}"
    p, r = tp / (tp + fp), tp / (tp + fn)
    print(f"Skill extraction on {len(LABELLED)} labelled examples: precision={p:.2f} recall={r:.2f}")

def test_etl_and_analytics():
    log = etl.run()
    raw = pd.read_csv(etl.RAW)
    assert log["duplicates_removed"] > 0 and log["clean_rows"] < len(raw)
    assert an.kpis().jobs == log["clean_rows"]
    # verify SQL result against independent pandas computation
    jobs = an.q("SELECT job_id, title, description FROM Jobs")
    py_count = sum("Python" in extract_skills(d) for d in jobs.description)
    sql_count = int(an.top_skills(n=50).set_index("skill").loc["Python", "jobs"])
    assert py_count == sql_count, (py_count, sql_count)
    assert set(an.options()[0]) == {"Data Analyst", "Data Engineer", "Machine Learning Engineer", "Software Developer"}
    assert not an.cooccurrence().empty and not an.role_skill_pct().empty and not an.trend(["Python"]).empty
    print("ETL + analytics checks passed (Python count:", sql_count, ")")

if __name__ == "__main__":
    test_extraction(); test_etl_and_analytics(); print("ALL TESTS PASSED")
