TalentBridge AI (HackNova 2026, Human Capital Exchange)

Internal talent discovery and workforce planning prototype. Fictional data, rule-based logic (no trained AI model, no API keys).

Features

Dashboard, evidence-backed profiles with correction, keyword CV extraction, explainable matching, what-if simulator, skill heatmap, Train/Move/Hire, human approve/reject.

Folder structure
TalentBridge/
  app.py
  requirements.txt
  README.md
  .streamlit/config.toml
Run (VS Code terminal, inside the folder)
python -m pip install -r requirements.txt
python -m streamlit run app.py
Test scenarios (fresh start)
Sales analytics: Aarav ranks first; Python, SQL, Data Analysis = Move; Power BI = Train (Ananya).
Retail forecasting: every skill = Move, but no single person has all of them.
Secure ML portal: Machine Learning and Cloud = Train; Cyber Security = Hire.
Meera is busy: she cannot be approved.
3-minute demo script
Problem (20s): "Companies hire outside without knowing what their own people can do."
Dashboard (20s): supply and shortages.
Matching (40s): run Sales analytics, show score parts and evidence.
Gaps (30s): Train vs Move, then Secure ML for Hire.
Simulator (40s): compare four scenarios; say they are estimates.
Decision Center (20s): approve with a reason.
Close (10s): "Rules are transparent and a human decides."
Limitations

Edits and decisions reset on refresh. Extraction ignores negation ("no Python"). Related-skill rules are our assumptions.