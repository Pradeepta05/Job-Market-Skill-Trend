"""ETL: raw CSV -> cleaned data -> SQLite database (Jobs, Skills, Job_Skills) + NLP skill extraction."""
import re, sqlite3, json
import pandas as pd
from skills import SKILLS, extract_skills

RAW, DB, LOG = "data/raw_jobs.csv", "data/jobs.db", "data/etl_log.json"

SCHEMA = """
DROP TABLE IF EXISTS Job_Skills; DROP TABLE IF EXISTS Skills; DROP TABLE IF EXISTS Jobs;
CREATE TABLE Jobs (job_id INTEGER PRIMARY KEY, title TEXT, company TEXT, location TEXT,
                   experience_years REAL, description TEXT, posted_date TEXT);
CREATE TABLE Skills (skill_id INTEGER PRIMARY KEY, skill_name TEXT UNIQUE, category TEXT);
CREATE TABLE Job_Skills (job_id INTEGER, skill_id INTEGER, extraction_method TEXT,
                   PRIMARY KEY (job_id, skill_id),
                   FOREIGN KEY (job_id) REFERENCES Jobs(job_id), FOREIGN KEY (skill_id) REFERENCES Skills(skill_id));
"""


def standardise_title(t: str) -> str:
    t = re.sub(r"\s+", " ", str(t)).strip().lower()
    if re.search(r"data analyst", t): return "Data Analyst"
    if re.search(r"data engineer", t): return "Data Engineer"
    if re.search(r"(ml|machine learning) engineer", t): return "Machine Learning Engineer"
    if re.search(r"software (engineer|developer)|\bsde\b", t): return "Software Developer"
    return "Other"


def parse_experience(x):
    nums = re.findall(r"\d+", str(x))
    return float(nums[0]) if nums else None  # lower bound of range


def clean(df: pd.DataFrame):
    log = {"raw_rows": len(df)}
    df = df.copy()
    df.columns = [c.strip().lower() for c in df.columns]
    before = len(df); df = df.drop_duplicates(subset=["job_id"]).drop_duplicates(
        subset=["title", "company", "location", "description"]); log["duplicates_removed"] = before - len(df)
    log["missing_description"] = int(df["description"].isna().sum())
    before = len(df); df = df.dropna(subset=["description"]); log["rows_dropped_no_description"] = before - len(df)
    log["missing_location_filled"] = int(df["location"].isna().sum())
    df["location"] = df["location"].fillna("Unknown").str.strip()
    df["title"] = df["title"].map(standardise_title)
    log["unknown_titles_dropped"] = int((df["title"] == "Other").sum())
    df = df[df["title"] != "Other"]
    df["experience_years"] = df["experience"].map(parse_experience)
    df["description"] = df["description"].str.replace(r"\s+", " ", regex=True).str.strip()
    df["posted_date"] = pd.to_datetime(df["posted_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    log["clean_rows"] = len(df)
    return df, log


def run(raw=RAW, db=DB):
    df, log = clean(pd.read_csv(raw))
    con = sqlite3.connect(db)
    con.executescript(SCHEMA)
    df[["job_id", "title", "company", "location", "experience_years", "description", "posted_date"]].to_sql(
        "Jobs", con, if_exists="append", index=False)
    skill_ids = {}
    for i, (name, (cat, _)) in enumerate(SKILLS.items(), 1):
        con.execute("INSERT INTO Skills VALUES (?,?,?)", (i, name, cat)); skill_ids[name] = i
    links = [(r.job_id, skill_ids[s], "dictionary+regex") for r in df.itertuples() for s in extract_skills(r.description)]
    con.executemany("INSERT INTO Job_Skills VALUES (?,?,?)", links)
    con.commit(); con.close()
    log["skill_links"] = len(links)
    json.dump(log, open(LOG, "w"), indent=2)
    return log


if __name__ == "__main__":
    for k, v in run().items(): print(f"{k:30s}{v}")
