"""Job Market Skill Trends Dashboard.  Run:  streamlit run app.py"""
import os, json
import plotly.express as px
import streamlit as st
import analytics as an, insights, etl

st.set_page_config(page_title="Job Market Skill Trends", page_icon="📊", layout="wide")
if not os.path.exists(an.DB):  # first run: build everything automatically
    if not os.path.exists(etl.RAW):
        import generate_data; generate_data.make().to_csv(etl.RAW, index=False)
    etl.run()

st.title("📊 Job Market Skill Trends Analytics")
st.caption("ETL → SQLite database → NLP skill extraction → SQL analytics. Built for learning/demo; results depend on the dataset used.")

all_roles, all_locs = an.options()
with st.sidebar:
    st.header("Filters")
    roles = st.multiselect("Job roles", all_roles, default=all_roles)
    locs = st.multiselect("Locations (empty = all)", all_locs)
    top_n = st.slider("How many skills to show", 5, 30, 15)
roles, locs = tuple(roles), tuple(locs)
if not roles:
    st.warning("Pick at least one role in the sidebar."); st.stop()

k = an.kpis(roles, locs)
c1, c2, c3 = st.columns(3)
c1.metric("Job postings", int(k.jobs)); c2.metric("Companies", int(k.companies)); c3.metric("Avg. experience (yrs)", k.avg_exp)

t1, t2, t3, t4, t5, t6 = st.tabs(["🏆 Top skills", "⚖️ Compare roles", "📈 Experience", "🔗 Skill pairs", "🕒 Trends", "📝 Summary & data quality"])

with t1:
    d = an.top_skills(roles, locs, top_n)
    st.plotly_chart(px.bar(d.sort_values("jobs"), x="jobs", y="skill", color="category", orientation="h",
                           title="Most frequently demanded skills (number of postings)"), width="stretch")
    cat = an.category_counts(roles, locs)
    st.plotly_chart(px.bar(cat, x="role", y="mentions", color="category", barmode="stack",
                           title="Skill categories by role"), width="stretch")
with t2:
    m = an.role_skill_pct(roles, locs, top_n)
    st.plotly_chart(px.imshow(m, text_auto=True, aspect="auto", color_continuous_scale="Blues",
                              labels=dict(color="% of postings"), title="% of postings in each role that mention the skill"), width="stretch")
with t3:
    e = an.experience(roles, locs)
    st.plotly_chart(px.box(e, x="role", y="experience_years", color="role", title="Experience required (years)"), width="stretch")
with t4:
    co = an.cooccurrence(roles, locs, min(top_n, 15))
    st.plotly_chart(px.imshow(co, text_auto=True, color_continuous_scale="Purples",
                              title="How often two skills appear in the same posting"), width="stretch")
with t5:
    pick = st.multiselect("Skills to track", an.top_skills(roles, locs, 30).skill.tolist(), default=an.top_skills(roles, locs, 3).skill.tolist())
    if pick:
        st.plotly_chart(px.line(an.trend(pick, roles, locs), x="month", y="jobs", color="skill", markers=True,
                                title="Postings mentioning each skill, by month"), width="stretch")
with t6:
    st.subheader("Key findings")
    st.markdown(insights.summary(roles, locs))
    st.caption("Add an ANTHROPIC_API_KEY environment variable to have an LLM rephrase these computed findings (optional).")
    st.subheader("ETL data-quality report")
    st.json(json.load(open(etl.LOG)))
