# EXPLAINER

## 1. Ledger Design

The system uses a ledger-based model instead of storing a mutable balance.  
Each transaction is recorded as an immutable `LedgerEntry` with types: credit, hold, debit, and release.

Balance is derived using database aggregation:

- Available Balance = credits + releases - holds - debits  
- This ensures correctness and prevents drift due to race conditions or partial updates.

---

## 2. Concurrency Control

To prevent race conditions during payout creation, I used:

- `transaction.atomic()` to ensure operations execute as a single transaction
- `select_for_update()` on the merchant row to acquire a row-level lock

This ensures that simultaneous payout requests cannot overdraw the balance.

---

## 3. Idempotency

Each payout request includes an `Idempotency-Key` scoped per merchant.

- Stored in the `Payout` model with a unique constraint `(merchant, idempotency_key)`
- If the same key is received again, the existing payout is returned instead of creating a duplicate

This protects against retries and network failures.

---

## 4. Payout Lifecycle (State Machine)

Payouts follow a controlled lifecycle:

- `pending → processing → completed`
- `pending → processing → failed`

Illegal transitions (like failed → completed) are prevented by logic in the payout processor.

---

## 5. Retry Logic

The payout processor simulates bank settlement and handles retries:

- Payouts stuck in `processing` for more than 30 seconds are retried
- Exponential backoff is used: 30s → 60s → 120s
- Maximum 3 attempts
- After max attempts, payout is marked `failed` and funds are released back

---

## 6. Money Integrity

All fund movements are recorded through ledger entries:

- On payout request → `hold`
- On success → `debit`
- On failure → `release`

This guarantees that:

> Sum of ledger entries always equals the true balance

No direct balance mutation is performed.

---

## 7. AI Audit

Initially, AI suggested calculating balances in Python after fetching rows, which could lead to inconsistencies under concurrency.

I replaced it with database-level aggregation using `Sum()` to ensure correctness and atomicity.
