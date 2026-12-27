# TRACE Lite — research and dataset findings

This report intentionally separates observations from interpretation. Re-run `python scripts/reproduce_results.py` after any source-data change.

## Data scope
The source CSV is expected to contain transaction_id, timestamp, sender_account, receiver_account, amount, channel, city and sender_account_age_days. The application validates required columns, parses timestamps and numeric fields, flags duplicates, missing values, negative values and self-transfers.

## Analytical approach
- Amount outliers are compared with a sender's prior transaction history using a robust median/MAD scale.
- Burst activity is measured from earlier sender events in a rolling one-hour window.
- Repeated-pair behaviour uses only earlier transfers for the same directed sender/receiver pair.
- Account age is a weak contextual signal and is not sufficient on its own to imply wrongdoing.
- City and channel remain descriptive; no unsupported geographic or channel risk claims are made.
- Candidate chains require forward time ordering and a bounded time gap.

## Interpretation
A pattern is a lead for analyst review, not proof of fraud, intent, or coordination. The dataset does not contain adjudicated outcomes, so predictive performance metrics and probability calibration cannot be estimated honestly.
