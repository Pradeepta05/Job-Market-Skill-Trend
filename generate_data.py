"""Creates a realistic *synthetic* job-postings CSV (data/raw_jobs.csv).
Replace it with a real dataset (e.g. from Kaggle) - see README.
It intentionally includes duplicates, missing values and messy titles so the ETL has work to do."""
import random
import pandas as pd

random.seed(42)
ROLES = {
    "Data Analyst": (["SQL", "Excel", "Tableau", "Power BI", "Python", "Statistics", "Pandas", "R programming", "MySQL"], (0, 4)),
    "Data Engineer": (["Python", "SQL", "Spark", "Airflow", "Kafka", "AWS", "ETL", "Docker", "PostgreSQL", "Snowflake", "Hadoop", "Scala", "Git"], (2, 8)),
    "Machine Learning Engineer": (["Python", "Machine Learning", "TensorFlow", "PyTorch", "Docker", "Kubernetes", "MLOps", "AWS", "Deep Learning", "NLP", "Git"], (2, 8)),
    "Software Developer": (["Java", "Python", "JavaScript", "Git", "Docker", "REST APIs", "MySQL", "Postgres", "MongoDB", "Linux", "C++", "Azure"], (0, 7)),
}
COMPANIES = ["Infosys", "TCS", "Wipro", "Accenture", "Flipkart", "Zomato", "Paytm", "Swiggy", "Amazon", "Microsoft", "Google", "Capgemini", "Cognizant", "Freshworks", "Zoho"]
CITIES = ["Bengaluru", "Hyderabad", "Pune", "Chennai", "Mumbai", "Delhi NCR", "Bhubaneswar", "Kolkata", "Remote"]
MESSY = {"Data Analyst": ["data analyst", "DATA ANALYST", "Sr. Data Analyst", "Data  Analyst "],
         "Data Engineer": ["data engineer", "Jr Data Engineer", "DATA ENGINEER", "Data Engineer "],
         "Machine Learning Engineer": ["ML Engineer", "machine learning engineer", "Machine Learning Engineer "],
         "Software Developer": ["Software Engineer", "software developer", "SDE", "Software Developer "]}
INTRO = ["We are hiring a {t} to join our growing team.", "Exciting opportunity for a {t} at a fast-moving company.", "Looking for a motivated {t} to build data-driven products."]
REQ = ["Strong hands-on experience with {s}.", "Proficiency in {s} is required.", "Knowledge of {s} is a plus.", "You will work daily with {s}.", "Experience using {s} in production."]
DATES = pd.date_range("2024-01-01", "2025-12-31", freq="D")


def make(n=1200):
    rows = []
    for i in range(n):
        role = random.choice(list(ROLES))
        pool, (lo, hi) = ROLES[role]
        skills = random.sample(pool, k=random.randint(3, min(7, len(pool))))
        title = random.choice(MESSY[role]) if random.random() < 0.6 else role
        desc = random.choice(INTRO).format(t=title) + " " + " ".join(random.choice(REQ).format(s=s) for s in skills)
        exp = random.randint(lo, hi)
        rows.append({"job_id": i + 1, "title": title, "company": random.choice(COMPANIES),
                     "location": random.choice(CITIES), "experience": f"{exp} years" if random.random() > .1 else f"{exp}-{exp+2} yrs",
                     "description": desc, "posted_date": str(random.choice(DATES).date())})
    df = pd.DataFrame(rows)
    # inject dirt
    df.loc[df.sample(40, random_state=1).index, "description"] = None
    df.loc[df.sample(30, random_state=2).index, "location"] = None
    df = pd.concat([df, df.sample(60, random_state=3)], ignore_index=True)  # duplicates
    return df


if __name__ == "__main__":
    df = make()
    df.to_csv("data/raw_jobs.csv", index=False)
    print(f"Wrote data/raw_jobs.csv with {len(df)} rows")
