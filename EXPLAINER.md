# EXPLAINER

Uses ledger entries for money integrity.
Uses transaction.atomic + select_for_update for concurrency safety.
Uses unique merchant + idempotency_key to prevent duplicates.
Failed payouts release held funds.
