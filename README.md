# Playto Payout Engine

Production-minded payout engine for Indian merchants receiving international payments.

## Tech Stack

- Django
- Django REST Framework
- SQLite (easy local setup)
- PostgreSQL-ready design
- Ledger-based accounting

## Features

- Merchant balance from immutable ledger entries
- Idempotent payout requests
- Concurrency-safe withdrawals
- Background payout processing simulation
- Refund on failed payouts
- Seeded demo merchant

## Setup

pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver

## API

POST /api/v1/payouts/

Header:
Idempotency-Key: unique-key

Body:
{
  "merchant_id":1,
  "amount_paise":6000
}

## Notes

Prioritized backend correctness, money integrity, and transactional safety.