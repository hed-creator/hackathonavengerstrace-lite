import pandas as pd
from core.analysis import load_and_score,account_summary,detect_chains

def sample():
 return pd.DataFrame([
 {"transaction_id":"a","timestamp":"2026-01-01 10:00:00","sender_account":"A","receiver_account":"B","amount":10,"channel":"web","city":"X","sender_account_age_days":100},
 {"transaction_id":"b","timestamp":"2026-01-01 10:05:00","sender_account":"B","receiver_account":"C","amount":11,"channel":"web","city":"X","sender_account_age_days":100},
 {"transaction_id":"c","timestamp":"2026-01-01 10:10:00","sender_account":"A","receiver_account":"C","amount":12,"channel":"web","city":"X","sender_account_age_days":100},
 ])

def test_pipeline_scores_bounded_and_deterministic():
 d=sample(); a,_=load_and_score(d); b,_=load_and_score(d)
 assert a.risk_score.tolist()==b.risk_score.tolist()
 assert a.risk_score.between(0,100).all()

def test_account_coverage():
 d,_=load_and_score(sample())
 assert set(account_summary(d).account)=={"A","B","C"}

def test_temporal_chain_detected():
 d,_=load_and_score(sample())
 chains=detect_chains(d)
 assert any("a" in x["transactions"] and "b" in x["transactions"] for x in chains)

def test_required_schema():
 d=sample().drop(columns=["city"])
 try: load_and_score(d)
 except ValueError as e: assert "city" in str(e)
 else: assert False
