from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.analysis import load_and_score

data = ROOT / "data" / "transactions.csv"
df, report = load_and_score(data)
if not report["valid"]:
    raise SystemExit("Dataset validation failed: " + "; ".join(report["issues"]))
out = df[["transaction_id", "risk_score"]].copy()
out["risk_score"] = out["risk_score"].astype("int64")
target = ROOT / "results.csv"
out.to_csv(target, index=False)
print(f"Created {target} with {len(out)} rows")
