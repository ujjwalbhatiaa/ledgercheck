"""ledgercheck - a tiny double-entry journal validator.

Reads a plain-text journal of transactions and reports, per transaction,
whether debits equal credits, plus closing balances per account.

Journal format (one posting per indented line, under its transaction header):

    2026-12-01 Coffee shop
        Expenses:Coffee      4.50
        Assets:Cash         -4.50

Amounts may be written as 4.50, -4.50 or 4.50 CAD. A transaction is balanced
when its postings sum to zero for each commodity. Blank lines and lines
starting with ';' or '#' are ignored.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation


class LedgerError(ValueError):
    """Raised when the journal cannot be parsed."""


@dataclass
class Posting:
    account: str
    amount: Decimal
    commodity: str = ""


@dataclass
class Transaction:
    date: str
    description: str
    postings: list = field(default_factory=list)
    line_no: int = 0

    def totals(self):
        totals = {}
        for posting in self.postings:
            totals[posting.commodity] = totals.get(posting.commodity, Decimal("0")) + posting.amount
        return totals

    def is_balanced(self):
        return all(total == 0 for total in self.totals().values())


def _parse_amount(token):
    text = token.replace(",", "")
    commodity = ""
    parts = text.split()
    if len(parts) == 2:
        text, commodity = parts
    elif len(parts) > 2:
        raise LedgerError("cannot parse amount %r" % token)
    try:
        return Decimal(text), commodity
    except InvalidOperation as exc:
        raise LedgerError("cannot parse amount %r" % token) from exc


def parse_journal(text):
    transactions = []
    current = None
    for line_no, raw in enumerate(text.splitlines(), start=1):
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith((";", "#")):
            continue
        if not line[0].isspace():
            parts = line.split(None, 1)
            if len(parts) < 2:
                raise LedgerError("line %d: transaction needs a date and a description" % line_no)
            current = Transaction(date=parts[0], description=parts[1].strip(), line_no=line_no)
            transactions.append(current)
            continue
        if current is None:
            raise LedgerError("line %d: posting before any transaction header" % line_no)
        fields = line.split()
        if len(fields) < 2:
            raise LedgerError("line %d: posting needs an account and an amount" % line_no)
        amount, commodity = _parse_amount(" ".join(fields[1:]))
        current.postings.append(Posting(account=fields[0], amount=amount, commodity=commodity))
    for transaction in transactions:
        if len(transaction.postings) < 2:
            raise LedgerError(
                "line %d: transaction has fewer than two postings" % transaction.line_no
            )
    return transactions


def balances(transactions):
    result = {}
    for transaction in transactions:
        for posting in transaction.postings:
            per_account = result.setdefault(posting.account, {})
            per_account[posting.commodity] = (
                per_account.get(posting.commodity, Decimal("0")) + posting.amount
            )
    return result


def unbalanced(transactions):
    return [transaction for transaction in transactions if not transaction.is_balanced()]
