"""Natural-language summary built from COMPUTED numbers. Uses an LLM only if ANTHROPIC_API_KEY is set (optional)."""
import os
import analytics as an


def facts(roles=(), locs=()):
    k, top = an.kpis(roles, locs), an.top_skills(roles, locs, 5)
    if k.jobs == 0: return []
    f = [f"The selection contains {int(k.jobs)} job postings from {int(k.companies)} companies, with an average experience requirement of {k.avg_exp} years.",
         "The most demanded skills are " + ", ".join(f"{r.skill} ({100*r.jobs/k.jobs:.0f}%)" for r in top.itertuples()) + "."]
    pct = an.role_skill_pct(roles, locs, 20)
    for role in pct.columns:
        s = pct[role].nlargest(3)
        f.append(f"For {role}, the top skills are " + ", ".join(f"{i} ({v:.0f}% of postings)" for i, v in s.items()) + ".")
    return f


def summary(roles=(), locs=()):
    f = facts(roles, locs)
    if not f: return "No data for the current filters."
    text = "\n\n".join(f"- {x}" for x in f)
    key = os.getenv("ANTHROPIC_API_KEY")
    if key:  # optional AI step: rewrites ONLY the computed facts into prose
        try:
            import anthropic
            msg = anthropic.Anthropic(api_key=key).messages.create(
                model="claude-sonnet-4-5", max_tokens=400,
                messages=[{"role": "user", "content": "Write a short friendly summary for a student using ONLY these facts, no new numbers:\n" + "\n".join(f)}])
            return msg.content[0].text
        except Exception:
            pass
    return text
