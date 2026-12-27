# TRACE Lite
**Transaction Risk Analysis & Connection Explorer — QUATATHON 2027, Case 2**

TRACE Lite is an explainable analyst workspace for validating transaction data, prioritising operations for human review, exploring account behaviour, visualising directed money flows and exporting the required transaction risk results.

## Run locally
Python 3.11 recommended.

```bash
git clone https://github.com/hed-creator/hackathonavengerstrace-lite.git
cd hackathonavengerstrace-lite
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

The default dataset is `data/transactions.csv`. A replacement CSV can be uploaded in the sidebar. No API key, database, or external AI service is required.

## Reproduce results and test
```bash
python scripts/reproduce_results.py
pytest -q
```

The export schema is exactly `transaction_id,risk_score`. Scores are integers from 0 to 100.

## Product modules
- Overview: dataset and risk distribution, daily activity, priority queue.
- Transactions and Risk: filtering, search, explanations and CSV download.
- Account Intelligence: independent account-level summary, inflows, outflows and counterparties.
- Network Graph: directed, aggregated transfer graph.
- Chains: temporally ordered candidate paths.
- Methodology: score components, thresholds and limitations.

## Methodology and responsible use
Transaction features use only earlier events for amount baselines, sender bursts and repeated-pair patterns. Candidate chains are post-hoc observations and are not presented as point-in-time predictions. Account scores are independently aggregated and do not copy a transaction's maximum score.

The dataset contains no confirmed fraud labels. TRACE Lite therefore does not claim calibrated fraud probabilities, accuracy, precision, recall, an optimised threshold, or proof of wrongdoing. A high score is a triage signal only; all findings require human review. The app does not block accounts or make enforcement decisions.

See [methodology](docs/METHODOLOGY.md), [architecture](docs/ARCHITECTURE.md), [research notes](docs/RESEARCH_FINDINGS.md), [five-page case report](submission/TRACE_Lite_Submission.pdf), [demo script](submission/DEMO_SCRIPT.md), and [slide outline](submission/SLIDE_OUTLINE.md).

## Deployment
Deploy as a Streamlit Community Cloud app using branch `main` and entry point `app.py`. A live deployment URL is not claimed until deployment and signed-out-browser verification have actually been completed.

## Submission status
Source, dataset, reproducible results export, tests, documentation and demo materials are included. Public hosting, recording/uploading a demo video, and replacing any team-member placeholders in a final presentation remain external actions that must be completed by the team.
