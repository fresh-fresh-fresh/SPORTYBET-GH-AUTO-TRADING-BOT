# Ghana Match Lab (paper dashboard)
 
Standalone prediction and simulated-results dashboard. It does not place bets or connect to a live feed.

## Run locally
From the repository root, with Python 3.10+:

```bash
python -m pip install -r dashboard/requirements.txt
python -m streamlit run dashboard/app.py
```

Enter a fixture, expected goals, market and decimal odds. Save a simulated pick and update its result after the match. SQLite stores results in dashboard/paper_results.sqlite3. Profit and ROI are simulated, not actual returns. Data is local to the machine; hosted ephemeral storage may be lost.

Ghana conventions: GHS, Africa/Accra. The legacy bot is unchanged and is not invoked by this dashboard. Do not run the legacy betting entry point for paper testing. Live fixtures, Elo, automated results and a verified Ghana feed are future work. No credentials are needed for this dashboard.
