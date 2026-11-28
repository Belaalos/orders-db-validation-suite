# Orders DB Validation Suite

![CI](https://github.com/Belaalos/orders-db-validation-suite/actions/workflows/ci.yml/badge.svg)

pytest checks that treat data like a testable product: a small SQLite shop database gets checked for nulls, duplicates, broken foreign keys, invalid values and totals that do not add up.

## What is covered

- Required columns never contain NULLs
- Customer emails are unique
- Referential integrity: every order has a customer, every item has an order
- Business rules: positive quantities, non-negative prices, known order statuses
- Order totals match the sum of their items

## How it works

`seed.py` builds `shop.db` from scratch with known data, then the suite in `tests/` runs its checks against a fresh copy in a temp folder. Nothing external is needed.

## Run it locally

```bash
pip install -r requirements.txt
pytest -v
```
