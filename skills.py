"""Skill dictionary + regex-based NLP skill extraction."""
import re

# standard name -> (category, [aliases/variations])
SKILLS = {
    "Python": ("Programming", ["python", "python3"]),
    "SQL": ("Programming", ["sql", "t-sql", "pl/sql"]),
    "R": ("Programming", ["r programming", "rstudio"]),
    "Java": ("Programming", ["java"]),
    "Scala": ("Programming", ["scala"]),
    "C++": ("Programming", ["c++", "cpp"]),
    "JavaScript": ("Programming", ["javascript", "js", "node.js", "nodejs"]),
    "PostgreSQL": ("Databases", ["postgresql", "postgres", "psql"]),
    "MySQL": ("Databases", ["mysql"]),
    "MongoDB": ("Databases", ["mongodb", "mongo db", "mongo"]),
    "Redis": ("Databases", ["redis"]),
    "Snowflake": ("Databases", ["snowflake"]),
    "AWS": ("Cloud", ["aws", "amazon web services", "s3", "ec2"]),
    "Azure": ("Cloud", ["azure", "microsoft azure"]),
    "GCP": ("Cloud", ["gcp", "google cloud", "bigquery"]),
    "Docker": ("Cloud", ["docker", "containers"]),
    "Kubernetes": ("Cloud", ["kubernetes", "k8s"]),
    "Spark": ("Data Processing", ["spark", "pyspark", "apache spark"]),
    "Hadoop": ("Data Processing", ["hadoop", "hdfs"]),
    "Kafka": ("Data Processing", ["kafka", "apache kafka"]),
    "Airflow": ("Data Processing", ["airflow", "apache airflow"]),
    "ETL": ("Data Processing", ["etl", "elt", "data pipelines", "data pipeline"]),
    "Pandas": ("Data Processing", ["pandas"]),
    "NumPy": ("Data Processing", ["numpy"]),
    "Excel": ("Analytics & BI", ["excel", "ms excel", "spreadsheets"]),
    "Tableau": ("Analytics & BI", ["tableau"]),
    "Power BI": ("Analytics & BI", ["power bi", "powerbi"]),
    "Statistics": ("Analytics & BI", ["statistics", "statistical analysis", "hypothesis testing"]),
    "Machine Learning": ("ML & AI", ["machine learning", "ml models", "scikit-learn", "sklearn"]),
    "Deep Learning": ("ML & AI", ["deep learning", "neural networks"]),
    "TensorFlow": ("ML & AI", ["tensorflow"]),
    "PyTorch": ("ML & AI", ["pytorch", "torch"]),
    "NLP": ("ML & AI", ["nlp", "natural language processing", "spacy", "nltk"]),
    "MLOps": ("ML & AI", ["mlops", "mlflow", "model deployment"]),
    "Git": ("Tools", ["git", "github", "version control"]),
    "Linux": ("Tools", ["linux", "unix", "bash"]),
    "REST APIs": ("Tools", ["rest api", "rest apis", "restful", "api development"]),
}

CATEGORIES = sorted({c for c, _ in SKILLS.values()})


def _pattern(alias: str) -> re.Pattern:
    # word-boundary match that also works for tokens like "c++" and "node.js"
    return re.compile(r"(?<![A-Za-z0-9+#])" + re.escape(alias) + r"(?![A-Za-z0-9+#])", re.I)


_COMPILED = [(name, cat, [_pattern(a) for a in aliases]) for name, (cat, aliases) in SKILLS.items()]


def extract_skills(text: str) -> list[str]:
    """Return the sorted list of standard skill names found in a job description."""
    if not isinstance(text, str):
        return []
    found = []
    for name, _cat, pats in _COMPILED:
        if name == "R":  # single letter is risky: only accept "R programming"/"RStudio"/"R," in skill lists
            if re.search(r"(?<![A-Za-z0-9])R(?=[,;/)]|\s+programming|\s+and\b)", text) and re.search(r"\bR\b", text):
                found.append(name)
                continue
        if any(p.search(text) for p in pats):
            found.append(name)
    return sorted(set(found))
