from __future__ import annotations
from collections import defaultdict, deque
from pathlib import Path
import numpy as np
import pandas as pd

REQUIRED=["transaction_id","timestamp","sender_account","receiver_account","amount","channel","city","sender_account_age_days"]

def load_and_score(source):
    df=source.copy() if isinstance(source, pd.DataFrame) else pd.read_csv(source)
    missing=[c for c in REQUIRED if c not in df.columns]
    if missing: raise ValueError("Отсутствуют обязательные столбцы: "+", ".join(missing))
    issues=[]
    if df.transaction_id.isna().any(): issues.append("Есть пустые transaction_id")
    if df.transaction_id.duplicated().any(): issues.append("Есть дубли transaction_id")
    df["timestamp"]=pd.to_datetime(df.timestamp,errors="coerce")
    if df.timestamp.isna().any(): issues.append("Есть некорректные timestamp")
    for c in ["amount","sender_account_age_days"]: df[c]=pd.to_numeric(df[c],errors="coerce")
    if df[["amount","sender_account_age_days"]].isna().any().any(): issues.append("Есть пропуски/нечисловые amount или sender_account_age_days")
    if (df.amount<0).any(): issues.append("Есть отрицательные суммы")
    if (df.sender_account_age_days<0).any(): issues.append("Есть отрицательный возраст аккаунта")
    if (df.sender_account==df.receiver_account).any(): issues.append("Есть самопереводы")
    df=df.sort_values(["timestamp","transaction_id"],kind="stable").reset_index(drop=True)
    # Point-in-time features: only records earlier than the current event are consulted.
    prior_amounts=defaultdict(list); prior_hour=defaultdict(deque); prior_pair=defaultdict(int)
    scores=[]; reasons=[]
    for r in df.itertuples():
        sender=r.sender_account; pair=(r.sender_account,r.receiver_account); ts=r.timestamp
        hist=prior_amounts[sender]
        amount_signal=0
        if len(hist)>=5:
            med=float(np.median(hist)); mad=float(np.median(np.abs(np.array(hist)-med)))
            scale=max(1.4826*mad,med*0.05,1.0)
            rz=(float(r.amount)-med)/scale
            if rz>=8: amount_signal=35
            elif rz>=5: amount_signal=25
            elif rz>=3: amount_signal=15
        dq=prior_hour[sender]
        while dq and (ts-dq[0]).total_seconds()>3600: dq.popleft()
        burst=20 if len(dq)>=5 else (10 if len(dq)>=3 else 0)
        repeat=15 if prior_pair[pair]>=4 else (8 if prior_pair[pair]>=2 else 0)
        young=10 if r.sender_account_age_days<=30 else (5 if r.sender_account_age_days<=90 else 0)
        night=5 if ts.hour<6 and (amount_signal or burst or repeat) else 0
        parts=[("unusual_amount",amount_signal),("sender_burst",burst),("repeated_pair",repeat),("young_sender",young),("night_context",night)]
        score=min(100,sum(v for _,v in parts))
        why=[f"{k} (+{v})" for k,v in parts if v]
        scores.append(int(score)); reasons.append("; ".join(why) if why else "No configured risk signals")
        hist.append(float(r.amount)); dq.append(ts); prior_pair[pair]+=1
    df["risk_score"]=scores
    df["risk_level"]=pd.cut(df.risk_score,[-1,39,69,100],labels=["Low","Medium","High"]).astype(str)
    df["risk_reasons"]=reasons
    valid=not issues
    return df,{"valid":valid,"issues":issues,"rows":len(df)}

def account_summary(df):
    rows=[]
    accounts=sorted(set(df.sender_account)|set(df.receiver_account))
    for a in accounts:
        sent=df[df.sender_account==a]; received=df[df.receiver_account==a]
        related=df[(df.sender_account==a)|(df.receiver_account==a)]
        counterparties=set(sent.receiver_account)|set(received.sender_account)
        n=len(related); high=int((related.risk_level=="High").sum())
        high_share=high/max(n,1)
        burstiness=min(1.0,n/30)
        concentration=1-len(counterparties)/max(n,1)
        score=round(100*(0.45*high_share+0.30*burstiness+0.25*max(0,concentration)))
        rows.append({"account":a,"account_score":score,"inflow":float(received.amount.sum()),"outflow":float(sent.amount.sum()),"transactions":n,"counterparties":len(counterparties),"high_risk_related":high})
    return pd.DataFrame(rows).sort_values("account_score",ascending=False).reset_index(drop=True)

def detect_chains(df,max_gap_hours=24,max_hops=4):
    ordered=df.sort_values("timestamp")
    outgoing=defaultdict(list)
    for r in ordered.itertuples(): outgoing[r.sender_account].append(r)
    found=[]; seen=set()
    for first in ordered.itertuples():
        path=[first]
        current=first.receiver_account
        for _ in range(max_hops-1):
            candidates=[x for x in outgoing.get(current,[]) if x.timestamp>path[-1].timestamp and (x.timestamp-path[-1].timestamp).total_seconds()<=max_gap_hours*3600]
            if not candidates: break
            nxt=min(candidates,key=lambda x:x.timestamp)
            path.append(nxt); current=nxt.receiver_account
            if len(path)>=2:
                ids=tuple(x.transaction_id for x in path)
                if ids not in seen:
                    seen.add(ids); found.append({"transactions":" → ".join(ids),"accounts":" → ".join([path[0].sender_account]+[x.receiver_account for x in path]),"hops":len(path),"start":path[0].timestamp,"end":path[-1].timestamp,"total_amount":float(sum(x.amount for x in path))})
    return found
