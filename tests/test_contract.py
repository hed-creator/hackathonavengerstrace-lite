from pathlib import Path
import pandas as pd
from core.analysis import load_and_score

ROOT = Path(__file__).resolve().parents[1]

def test_case_dataset_contract():
    df, report = load_and_score(ROOT / "data" / "transactions.csv")
    assert report["valid"], report["issues"]
    assert len(df) == 1000
    assert df.transaction_id.notna().all()
    assert df.transaction_id.is_unique
    assert df.risk_score.between(0, 100).all()
    assert df.risk_score.notna().all()

def test_results_contract_if_present():
    path = ROOT / "results.csv"
    if not path.exists():
        return
    out = pd.read_csv(path)
    assert list(out.columns) == ["transaction_id", "risk_score"]
    assert len(out) == 1000
    assert out.transaction_id.is_unique
    assert out.risk_score.between(0, 100).all()
