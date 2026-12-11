"""SQL analytics on the SQLite database."""
import sqlite3
import pandas as pd

DB = "data/jobs.db"


def q(sql, params=()):
    con = sqlite3.connect(DB)
    try: return pd.read_sql_query(sql, con, params=params)
    finally: con.close()


def _where(roles, locs):
    clauses, params = [], []
    if roles: clauses.append(f"j.title IN ({','.join('?'*len(roles))})"); params += list(roles)
    if locs: clauses.append(f"j.location IN ({','.join('?'*len(locs))})"); params += list(locs)
    return ("WHERE " + " AND ".join(clauses)) if clauses else "", params


def options():
    return (q("SELECT DISTINCT title FROM Jobs ORDER BY 1")["title"].tolist(),
            q("SELECT DISTINCT location FROM Jobs ORDER BY 1")["location"].tolist())


def kpis(roles=(), locs=()):
    w, p = _where(roles, locs)
    return q(f"SELECT COUNT(*) jobs, COUNT(DISTINCT company) companies, ROUND(AVG(experience_years),1) avg_exp FROM Jobs j {w}", p).iloc[0]


def top_skills(roles=(), locs=(), n=15):
    w, p = _where(roles, locs)
    return q(f"""SELECT s.skill_name skill, s.category, COUNT(*) jobs FROM Job_Skills js
                 JOIN Jobs j USING(job_id) JOIN Skills s USING(skill_id) {w}
                 GROUP BY s.skill_id ORDER BY jobs DESC LIMIT {int(n)}""", p)


def role_skill_pct(roles=(), locs=(), n=12):
    """% of postings in each role that mention each skill (top-n skills overall)."""
    w, p = _where(roles, locs)
    df = q(f"""SELECT j.title role, s.skill_name skill, COUNT(*) c FROM Job_Skills js
               JOIN Jobs j USING(job_id) JOIN Skills s USING(skill_id) {w} GROUP BY 1,2""", p)
    tot = q(f"SELECT title role, COUNT(*) total FROM Jobs j {w} GROUP BY 1", p)
    df = df.merge(tot, on="role"); df["pct"] = (100 * df.c / df.total).round(1)
    top = df.groupby("skill").c.sum().nlargest(n).index
    return df[df.skill.isin(top)].pivot(index="skill", columns="role", values="pct").fillna(0)


def category_counts(roles=(), locs=()):
    w, p = _where(roles, locs)
    return q(f"""SELECT j.title role, s.category, COUNT(*) mentions FROM Job_Skills js
                 JOIN Jobs j USING(job_id) JOIN Skills s USING(skill_id) {w} GROUP BY 1,2""", p)


def experience(roles=(), locs=()):
    w, p = _where(roles, locs)
    return q(f"SELECT title role, experience_years FROM Jobs j {w}", p).dropna()


def cooccurrence(roles=(), locs=(), n=12):
    w, p = _where(roles, locs)
    top = top_skills(roles, locs, n).skill.tolist()
    pairs = q(f"""SELECT a.skill_name s1, b.skill_name s2, COUNT(*) c FROM Job_Skills x
                  JOIN Job_Skills y ON x.job_id=y.job_id AND x.skill_id<y.skill_id
                  JOIN Skills a ON a.skill_id=x.skill_id JOIN Skills b ON b.skill_id=y.skill_id
                  JOIN Jobs j ON j.job_id=x.job_id {w} GROUP BY 1,2""", p)
    pairs = pairs[pairs.s1.isin(top) & pairs.s2.isin(top)]
    m = pd.DataFrame(0, index=top, columns=top)
    for r in pairs.itertuples(): m.loc[r.s1, r.s2] = m.loc[r.s2, r.s1] = r.c
    return m


def trend(skill_names, roles=(), locs=()):
    w, p = _where(roles, locs)
    ph = ",".join("?" * len(skill_names))
    return q(f"""SELECT substr(j.posted_date,1,7) month, s.skill_name skill, COUNT(*) jobs FROM Job_Skills js
                 JOIN Jobs j USING(job_id) JOIN Skills s USING(skill_id)
                 {w + ' AND' if w else 'WHERE'} s.skill_name IN ({ph}) GROUP BY 1,2 ORDER BY 1""", p + list(skill_names))
