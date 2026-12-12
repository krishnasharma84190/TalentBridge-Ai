"""TalentBridge AI - HackNova 2026. Rule-based prototype using fictional data only."""
import re
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="TalentBridge AI", page_icon="🧩", layout="wide")

NEEDED = 3  # proficiency level a project needs
LEVELS = "1 Beginner · 2 Working · 3 Advanced · 4 Expert"

# name, role, available, experience summary, {skill: (level, evidence)}
RAW = [
 ("Aarav Mehta","Data Analyst",True,"Retail sales analytics and forecasting.",{"Python":(4,"Built a sales analysis project"),"SQL":(4,"Wrote queries for a retail dataset"),"Data Analysis":(4,"Led a sales trend study"),"Forecasting":(3,"Created a demand forecast"),"Excel":(4,"Advanced spreadsheet reporting")}),
 ("Diya Sharma","Frontend Developer",True,"Dashboards and web interfaces.",{"React":(4,"Built a React dashboard"),"JavaScript":(4,"Built interactive web pages"),"CSS":(4,"Designed responsive layouts"),"HTML":(4,"Built web interfaces")}),
 ("Kabir Khan","Finance Analyst",True,"Revenue planning and reporting.",{"Excel":(4,"Created monthly finance reports"),"Forecasting":(4,"Forecasted quarterly revenue"),"Statistics":(3,"Analysed business trends"),"Retail Domain":(2,"Supported a retail client report")}),
 ("Meera Iyer","Software Engineer",False,"Internal automation and reporting portals.",{"Python":(4,"Built internal automation"),"SQL":(3,"Maintained reporting queries"),"React":(3,"Contributed to a React portal"),"Power BI":(3,"Built a management report")}),
 ("Rohan Verma","Operations Associate",True,"Store operations improvement.",{"Retail Domain":(4,"Improved store operations"),"Excel":(3,"Maintained inventory sheets"),"Data Analysis":(2,"Prepared weekly summaries")}),
 ("Sara Joseph","Data Engineer",True,"Data pipelines and ETL.",{"Python":(4,"Built ETL scripts"),"SQL":(4,"Designed data transformations"),"Data Engineering":(4,"Maintained a data pipeline"),"Cloud":(2,"Cloud fundamentals project")}),
 ("Ishaan Patel","Product Designer",True,"Prototypes and usability studies.",{"Figma":(4,"Designed a product prototype"),"User Research":(3,"Ran usability interviews"),"HTML":(2,"Created a portfolio page")}),
 ("Ananya Das","Marketing Associate",True,"Retail campaign analytics.",{"Retail Domain":(3,"Worked on a retail campaign"),"Data Analysis":(3,"Analysed campaign results"),"Excel":(3,"Built campaign trackers"),"Power BI":(2,"Made a campaign dashboard")}),
 ("Nikhil Rao","Support Engineer",True,"Server support and scripting.",{"Cloud":(2,"Migrated a test server"),"Python":(2,"Wrote support scripts")}),
 ("Priya Nair","Business Analyst",False,"Requirements and reporting.",{"SQL":(2,"Pulled report data"),"Excel":(4,"Built planning models"),"User Research":(2,"Gathered user needs")}),
]

PROJECTS = {
 "Sales analytics dashboard": "We need Python, SQL, Power BI and data analysis.",
 "Retail demand forecasting": "Need a data engineer, time-series forecasting, a React.js developer and retail knowledge.",
 "Secure ML customer portal": "Need React, Python, machine learning, cloud and cyber security.",
}

ALIASES = {"reactjs":"React","react.js":"React","react":"React","frontend":"React","front-end":"React",
 "js":"JavaScript","javascript":"JavaScript","time series forecasting":"Forecasting",
 "time-series forecasting":"Forecasting","demand forecasting":"Forecasting","forecasting":"Forecasting",
 "data engineer":"Data Engineering","data engineering":"Data Engineering","retail":"Retail Domain",
 "python":"Python","sql":"SQL","excel":"Excel","html":"HTML","css":"CSS","statistics":"Statistics",
 "figma":"Figma","user research":"User Research","data analysis":"Data Analysis","cloud":"Cloud",
 "power bi":"Power BI","powerbi":"Power BI","machine learning":"Machine Learning",
 "cyber security":"Cyber Security","cybersecurity":"Cyber Security"}
SKILLS = sorted(set(ALIASES.values()))

# Foundation skills that make training realistic (our assumption, edit as needed)
RELATED = {"Power BI":["Excel","Data Analysis"], "Machine Learning":["Statistics","Python"],
 "Cloud":["Data Engineering"], "Cyber Security":["Cloud"], "React":["JavaScript"],
 "Data Engineering":["SQL","Python"], "Forecasting":["Statistics"]}


def extract_skills(text):
    """Keyword matching, longest phrase first."""
    remaining, found = text.lower(), []
    for word in sorted(ALIASES, key=len, reverse=True):
        pattern = r"(?<![\w.])" + re.escape(word) + r"(?!\w)"
        if re.search(pattern, remaining):
            if ALIASES[word] not in found:
                found.append(ALIASES[word])
            remaining = re.sub(pattern, " ", remaining)
    return found


def employee_score(emp, required):
    """required = {skill: needed level}. Returns (score, reasons, missing)."""
    reasons, missing = [], []
    for skill, needed in required.items():
        if skill in emp["skills"]:
            level, evidence = emp["skills"][skill]
            reasons.append({"skill":skill, "level":level, "evidence":evidence,
                            "score":round(min(level / needed, 1) * 100)})
        else:
            missing.append(skill)
    n = max(1, len(required))
    coverage = len(reasons) / n * 100
    proficiency = sum(r["score"] for r in reasons) / n
    final = round(0.7 * coverage + 0.2 * proficiency + 0.1 * (100 if emp["available"] else 0))
    return final, reasons, missing


def rank(required):
    results = [(employee_score(e, {s: NEEDED for s in required}), e) for e in employees]
    return sorted([r for r in results if r[0][1]], key=lambda r: r[0][0], reverse=True)


def level_of(emp, skill):
    return emp["skills"].get(skill, (0, ""))[0]


def recommend(skill):
    """Move, Train or Hire, with the reason."""
    free = [e for e in employees if e["available"]]
    experts = [e for e in free if level_of(e, skill) >= NEEDED]
    if experts:
        best = max(experts, key=lambda e: level_of(e, skill))
        return "Move", f"{best['name']} is available at level {level_of(best, skill)}."
    busy = [e["name"] for e in employees if level_of(e, skill) >= NEEDED]
    note = f" Busy expert: {', '.join(busy)}." if busy else ""
    for e in sorted(free, key=lambda e: level_of(e, skill), reverse=True):
        base = [s for s in RELATED.get(skill, []) if level_of(e, s) >= NEEDED]
        if level_of(e, skill) or base:
            why = f"level {level_of(e, skill)} in it" if level_of(e, skill) else f"a foundation in {', '.join(base)}"
            return "Train", f"{e['name']} is available and has {why}.{note}"
    return "Hire", f"No available employee has this skill or a listed foundation.{note}"


def team_scores(required, team):
    """Best available level per skill -> (ready coverage %, team match %)."""
    best = [max([level_of(e, s) for e in team if e["available"]], default=0) for s in required]
    n = max(1, len(best))
    ready = sum(b >= NEEDED for b in best) / n * 100
    match = (70 * sum(b > 0 for b in best) + 30 * sum(min(b / NEEDED, 1) for b in best)) / n
    return round(ready), round(match)


def skill_table():
    demand = [s for text in PROJECTS.values() for s in extract_skills(text)]
    rows = []
    for s in SKILLS:
        levels = [level_of(e, s) for e in employees if level_of(e, s)]
        ready = sum(e["available"] and level_of(e, s) >= NEEDED for e in employees)
        rows.append({"Skill":s, "People":len(levels),
                     "Average level":round(sum(levels) / len(levels), 1) if levels else 0,
                     "Ready now":ready, "Sample project demand":demand.count(s),
                     "Status":"Shortage" if not ready else ("Low" if ready == 1 else "Covered")})
    return pd.DataFrame(rows)


if "employees" not in st.session_state:
    st.session_state.employees = [
        {"id":f"TB{i:03}", "name":n, "role":r, "available":a, "summary":t, "skills":dict(k)}
        for i, (n, r, a, t, k) in enumerate(RAW, 1)]
    st.session_state.project = "Sales analytics dashboard"
    st.session_state.required = extract_skills(PROJECTS[st.session_state.project])
    st.session_state.log = []
employees = st.session_state.employees
required = st.session_state.required

st.sidebar.title("🧩 TalentBridge AI")
page = st.sidebar.radio("Navigation", ["Executive Dashboard", "Employee Intelligence", "Project Matching",
    "Workforce Simulator", "Skill Gap Analysis", "Decision Center"])
st.sidebar.caption(f"Active project: {st.session_state.project}")
st.sidebar.info("Fictional data. Rule-based recommendations, not a trained AI model. Humans decide.")
st.title(page)

if page == "Executive Dashboard":
    table = skill_table()
    c = st.columns(5)
    c[0].metric("Employees", len(employees))
    c[1].metric("Available", sum(e["available"] for e in employees))
    c[2].metric("Skills identified", int((table["People"] > 0).sum()))
    coverage = [team_scores(extract_skills(t), employees)[0] for t in PROJECTS.values()]
    c[3].metric("Avg project coverage", f"{round(sum(coverage) / len(coverage))}%")
    c[4].metric("Active requirements", len(required))
    st.plotly_chart(px.bar(table, x="Skill", y=["People", "Ready now"], barmode="group",
                           title="Skill supply", color_discrete_sequence=["#0B2A5B", "#4A90E2"]))
    st.subheader("Workforce insights")
    short = table[table["Status"] == "Shortage"]["Skill"].tolist()
    low = table[table["Status"] == "Low"]["Skill"].tolist()
    st.error("No available level 3+ employee: " + (", ".join(short) or "none"))
    st.warning("Depends on only one available expert: " + (", ".join(low) or "none"))

elif page == "Employee Intelligence":
    if "saved" in st.session_state:
        st.success(st.session_state.pop("saved"))
    name = st.selectbox("Employee", [e["name"] for e in employees])
    me = next(e for e in employees if e["name"] == name)
    with st.container(border=True):
        st.subheader(f"{me['id']} · {me['name']} · {me['role']}")
        st.write(me["summary"])
        st.caption("🟢 Available" if me["available"] else "🔴 Busy")
    table = pd.DataFrame([{"Skill":s, "Level":v[0], "Evidence":v[1]} for s, v in me["skills"].items()],
                         columns=["Skill", "Level", "Evidence"])
    if me["skills"]:
        st.plotly_chart(px.bar(table, x="Level", y="Skill", orientation="h", range_x=[0, 4]))
    st.caption(LEVELS)
    st.subheader("Inspect and correct profile")
    edited = st.data_editor(table, num_rows="dynamic", hide_index=True, key=f"edit_{name}", column_config={
        "Skill": st.column_config.SelectboxColumn(options=SKILLS),
        "Level": st.column_config.NumberColumn(min_value=1, max_value=4, step=1)})
    free = st.checkbox("Available for a new project", value=me["available"], key=f"free_{name}")
    if st.button("Save profile"):
        rows = edited.to_dict("records")
        if any(pd.isna(r["Skill"]) or pd.isna(r["Level"]) or pd.isna(r["Evidence"])
               or not str(r["Evidence"]).strip() for r in rows):
            st.error("Every row needs a skill, level and evidence.")
        elif len({r["Skill"] for r in rows}) != len(rows):
            st.error("Each skill can appear only once.")
        else:
            me["skills"] = {r["Skill"]:(int(r["Level"]), str(r["Evidence"]).strip()) for r in rows}
            me["available"] = free
            st.session_state.saved = "Profile saved."
            st.rerun()
    st.subheader("CV / work summary skill extraction")
    cv = st.text_area("Paste fictional text only")
    if st.button("Extract skills"):
        found = extract_skills(cv)
        if found:
            st.success(", ".join(found) + ". Add correct ones in the table above.")
        else:
            st.warning("No supported skills found.")

elif page == "Project Matching":
    names = list(PROJECTS)
    choice = st.selectbox("Sample scenario", names)
    text = st.text_area("Project description", PROJECTS[choice], key=f"text_{choice}")
    if st.button("Find internal talent", type="primary"):
        found = extract_skills(text)
        if found:
            st.session_state.required, st.session_state.project = found, choice
            st.rerun()
        else:
            st.warning("No supported skills found. Previous project is still active.")
    st.write("**Showing results for:** " + ", ".join(required))
    st.info("Score = 70% skill coverage + 20% proficiency (level 3 = full) + 10% availability")
    for (score, reasons, missing), emp in rank(required)[:5]:
        with st.container(border=True):
            st.subheader(f"{emp['name']} · {score}%")
            c = st.columns(3)
            c[0].metric("Skill coverage", f"{round(len(reasons) / len(required) * 100)}%")
            c[1].metric("Proficiency", f"{round(sum(r['score'] for r in reasons) / len(required))}%")
            c[2].metric("Availability", "100%" if emp["available"] else "0%")
            st.progress(score / 100)
            st.write(f"**Why this rank:** matches {len(reasons)} of {len(required)} skills; "
                     + ("available now." if emp["available"] else "currently busy."))
            for item in reasons:
                st.write(f"- **{item['skill']}** (level {item['level']}/4, {item['score']}% skill score): {item['evidence']}")
            if missing:
                st.write("**Missing:** " + ", ".join(missing))

elif page == "Workforce Simulator":
    st.write("**Project skills:** " + ", ".join(required))
    st.warning("Simulated estimates only, not guaranteed outcomes.")
    who = st.selectbox("Train: employee", [e["name"] for e in employees if e["available"]] or ["None"])
    skill = st.selectbox("Train: skill (assume level 3 is reached)", required)
    busy = st.selectbox("Move: free up a busy employee", [e["name"] for e in employees if not e["available"]] or ["None"])
    hires = st.multiselect("Hire: skills of a new person (assume level 3)", required,
                           default=[s for s in required if recommend(s)[0] != "Move"])
    trained = [{**e, "skills":{**e["skills"], skill:(max(NEEDED, level_of(e, skill)), "Simulated")}}
               if e["name"] == who else e for e in employees]
    moved = [{**e, "available":True} if e["name"] == busy else e for e in employees]
    hired = employees + [{"available":True, "skills":{s:(NEEDED, "Simulated") for s in hires}}]
    rows = [{"Scenario":label, "Ready coverage %":r, "Team match %":m}
            for label, team in [("Current", employees), ("Train", trained), ("Move", moved), ("Hire", hired)]
            for r, m in [team_scores(required, team)]]
    result = pd.DataFrame(rows)
    st.plotly_chart(px.bar(result, x="Scenario", y=["Ready coverage %", "Team match %"], barmode="group", range_y=[0, 100]))
    st.dataframe(result, hide_index=True)
    st.caption("Team values use the best available level per skill. Ready = level 3+. "
               "Team match = 70% skill coverage + 30% proficiency. Each scenario is compared separately.")

elif page == "Skill Gap Analysis":
    st.subheader("Train / Move / Hire for the active project")
    for s in required:
        action, why = recommend(s)
        {"Move":st.success, "Train":st.warning, "Hire":st.error}[action](f"**{s}: {action.upper()}** · {why}")
    st.subheader("Company skill heatmap")
    matrix = pd.DataFrame([[level_of(e, s) for s in SKILLS] for e in employees],
                          index=[e["name"] for e in employees], columns=SKILLS)
    st.plotly_chart(px.imshow(matrix, color_continuous_scale="Blues", zmin=0, zmax=4, aspect="auto"))
    st.dataframe(skill_table(), hide_index=True)

else:
    st.write("A manager must approve or reject. Nothing is assigned automatically.")
    ranked = rank(required)
    if not ranked:
        st.info("No matching candidate. See Skill Gap Analysis.")
    else:
        pick = st.selectbox("Candidate", range(len(ranked)),
                            format_func=lambda i: f"{ranked[i][1]['name']} ({ranked[i][0][0]}%)")
        (score, reasons, missing), emp = ranked[pick]
        st.write("**Matched:** " + ", ".join(r["skill"] for r in reasons))
        st.write("**Missing:** " + (", ".join(missing) or "none"))
        note = st.text_input("Manager's reason (required)")
        if not emp["available"]:
            st.warning("This employee is busy, so approval is disabled.")
        c = st.columns(2)
        approve = c[0].button("✅ Approve", disabled=not emp["available"])
        reject = c[1].button("❌ Reject")
        if approve or reject:
            if note.strip():
                st.session_state.log.append({"Project":st.session_state.project, "Employee":emp["name"],
                    "Score":score, "Decision":"Approved" if approve else "Rejected", "Reason":note.strip()})
            else:
                st.error("Write a reason first.")
    if st.session_state.log:
        st.subheader("Decision log (this session)")
        st.dataframe(st.session_state.log, hide_index=True)
    st.caption("No gender, age, caste, religion or other protected attributes are used.")
