"""Standalone Ghana prediction and paper-results dashboard."""
import math
import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Ghana Match Lab", layout="wide")
st.title("Ghana Match Lab")
st.caption("Paper tracking only • GHS • Africa/Accra • No real bets")
db = sqlite3.connect(Path(__file__).with_name("paper_results.sqlite3"))
db.execute("""CREATE TABLE IF NOT EXISTS picks (
 id INTEGER PRIMARY KEY, fixture TEXT, home_rate REAL, away_rate REAL,
 market TEXT, probability REAL, odds REAL, stake REAL, result TEXT DEFAULT 'Pending')""")
db.commit()

def probabilities(h, a):
    def pmf(k, rate):
        return math.exp(-rate) * rate**k / math.factorial(k)
    scores = [(i, j, pmf(i,h)*pmf(j,a)) for i in range(21) for j in range(21)]
    return {
        "Home win": sum(p for i,j,p in scores if i>j),
        "Draw": sum(p for i,j,p in scores if i==j),
        "Away win": sum(p for i,j,p in scores if i<j),
        "Over 2.5": sum(p for i,j,p in scores if i+j>=3),
        "BTTS Yes": sum(p for i,j,p in scores if i>0 and j>0),
    }

st.subheader("Match model")
with st.form("new"):
    fixture = st.text_input("Fixture (home vs away)")
    c1,c2 = st.columns(2)
    h = c1.number_input("Home expected goals", 0.0, 8.0, 1.5, 0.1)
    a = c2.number_input("Away expected goals", 0.0, 8.0, 1.1, 0.1)
    market = st.selectbox("Market", list(probabilities(h,a)))
    odds = st.number_input("Decimal odds", min_value=1.01, value=2.0, step=0.01)
    stake = st.number_input("Simulated stake (GHS)", min_value=1.0, value=10.0)
    save = st.form_submit_button("Calculate and save paper pick")
p = probabilities(h,a)[market]
st.write(f"Model probability: {p:.1%} | Expected return per GHS: {p*odds-1:+.2f}")
if save:
    if not fixture.strip():
        st.error("Enter a fixture first.")
    else:
        db.execute("INSERT INTO picks(fixture,home_rate,away_rate,market,probability,odds,stake) VALUES (?,?,?,?,?,?,?)", (fixture.strip(),h,a,market,p,odds,stake))
        db.commit()
        st.success("Paper pick saved.")

st.subheader("Paper results")
rows = pd.read_sql_query("SELECT * FROM picks ORDER BY id DESC", db)
if rows.empty:
    st.info("Save a paper pick to begin tracking.")
else:
    settled = rows[rows.result.isin(["Win","Loss","Void"])]
    profit = sum((r.stake*(r.odds-1) if r.result=="Win" else -r.stake if r.result=="Loss" else 0) for r in settled.itertuples())
    total = settled.stake.sum()
    c1,c2,c3 = st.columns(3)
    c1.metric("Settled", len(settled))
    c2.metric("Paper P/L (GHS)", f"{profit:.2f}")
    c3.metric("ROI", f"{profit/total:.1%}" if total else "—")
    st.dataframe(rows, hide_index=True)
    with st.form("settle"):
        pick = st.selectbox("Pick ID", rows.id.tolist())
        result = st.selectbox("Result", ["Pending","Win","Loss","Void"])
        if st.form_submit_button("Update result"):
            db.execute("UPDATE picks SET result=? WHERE id=?", (result,int(pick)))
            db.commit()
            st.rerun()
st.caption("Independent Poisson goals assumption. Expected goals are entered manually; estimates are not guarantees. Results are entered manually.")
