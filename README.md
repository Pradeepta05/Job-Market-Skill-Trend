# Job Market Skill Trends Analytics (Data Engineering + NLP)
Minor project – B.Tech AIML, Jagannath University. Author: Pradeepta Priyadarshini Bhanja. Guide: Himanshu Sharma.

## Run (3 commands)
```
pip install -r requirements.txt
python test_project.py        # builds DB + runs tests
streamlit run app.py          # opens the dashboard in your browser
```

## Files
| File | Role |
|---|---|
| generate_data.py | Makes a synthetic job-postings CSV (with duplicates/missing values) |
| etl.py | Extract → clean → load into SQLite (Jobs, Skills, Job_Skills) + data-quality log |
| skills.py | Skill dictionary (37 skills, 6 categories) + regex NLP extraction ("Postgres"→PostgreSQL) |
| analytics.py | SQL analytics: top skills, role comparison, experience, co-occurrence, monthly trend |
| insights.py | Summary of computed findings; optional LLM rewrite if ANTHROPIC_API_KEY is set |
| app.py | Streamlit + Plotly dashboard |
| test_project.py | Labelled-example evaluation of extraction + analytics verification |

## Using a real dataset
Put a CSV at `data/raw_jobs.csv` with columns: job_id, title, company, location, experience, description, posted_date, then run `python etl.py`.

## Deviations from synopsis (state these in your viva)
- SQLite is used instead of PostgreSQL/MySQL (same 3-table schema, zero setup).
- Regex + dictionary NLP only; spaCy/NLTK not required.
- The bundled data is **synthetic** – findings reflect the generator, not the real market.
