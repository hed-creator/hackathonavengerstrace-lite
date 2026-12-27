# Архитектура

- app.py — Streamlit UI и маршрутизация разделов.
- core/analysis.py — загрузка, schema validation, point-in-time признаки, transaction score, account aggregation, temporal chain candidates.
- data/transactions.csv — исходный CSV кейса.
- results.csv — экспортный контракт transaction_id,risk_score.
- tests/ — unit tests.
- .github/workflows/tests.yml — автоматический pytest на push и pull request.

Пайплайн: CSV → schema checks → timestamp/number parsing → chronological sort → prior-only feature calculation → score/level/reasons → account/network views → results export.
