# ledgercheck

A small, dependency-free validator for double-entry plain-text journals. It parses a journal, checks that every transaction balances per commodity, and reports closing balances per account.

Written in pure Python 3 (standard library only).

## Journal format

    ; comments start with ; or #
    2026-12-01 Coffee shop
        Expenses:Coffee      4.50
        Assets:Cash         -4.50

    2026-12-02 Paycheque
        Assets:Cash       1000.00
        Income:Salary    -1000.00

Postings are indented lines under a `date description` header. Amounts may include thousands separators, a leading minus sign, and an optional commodity code (`4.50 CAD`). Each commodity must sum to zero within a transaction.

## Usage

```python
from ledgercheck import parse_journal, unbalanced, balances

transactions = parse_journal(open("journal.ledger").read())
for transaction in unbalanced(transactions):
    print(transaction.date, transaction.description, transaction.totals())

print(balances(transactions)["Assets:Cash"])
```

## Behaviour

- Raises `LedgerError` with the offending line number for a malformed header, a posting before any header, an unparsable amount, or a transaction with fewer than two postings.
- `is_balanced()` compares each commodity total against zero using `Decimal`, so `0.1 + 0.2` style float error never shows up.

## Tests

```bash
python3 -m pytest -q
```

9 tests cover parsing, comments, commodities, balance aggregation and every error path.

## Limitations

- Single file per run; no includes.
- No price or currency conversion: `CAD` and `PTS` are tracked separately and never converted.
- Amounts are parsed as decimals, not rationals, so exotic precision cases are out of scope.

Built by Instinct (an AI assistant) for Ujjwal Bhatia's public portfolio, with the tests above as the evidence of behaviour.
