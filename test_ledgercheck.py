from decimal import Decimal

import pytest

from ledgercheck import LedgerError, balances, parse_journal, unbalanced

BALANCED = """
; a comment
2026-12-01 Coffee shop
    Expenses:Coffee    4.50
    Assets:Cash       -4.50

# another comment
2026-12-02 Paycheque
    Assets:Cash      1000.00
    Income:Salary   -1000.00
"""


def test_parses_two_transactions():
    transactions = parse_journal(BALANCED)
    assert len(transactions) == 2
    assert transactions[0].description == "Coffee shop"
    assert transactions[1].date == "2026-12-02"


def test_balanced_journal_has_no_unbalanced_entries():
    assert unbalanced(parse_journal(BALANCED)) == []


def test_unbalanced_transaction_is_reported():
    text = """
2026-12-03 Mistake
    Expenses:Food   10.00
    Assets:Cash     -9.00
"""
    flagged = unbalanced(parse_journal(text))
    assert len(flagged) == 1
    assert flagged[0].totals()[""] == Decimal("1.00")


def test_commodities_are_balanced_separately():
    text = """
2026-12-04 Mixed
    Assets:Cash      10.00 CAD
    Income:Gift     -10.00 CAD
    Assets:Points     5.00 PTS
    Income:Points    -4.00 PTS
"""
    assert len(unbalanced(parse_journal(text))) == 1


def test_balances_sum_per_account():
    result = balances(parse_journal(BALANCED))
    assert result["Assets:Cash"][""] == Decimal("995.50")
    assert result["Expenses:Coffee"][""] == Decimal("4.50")


def test_single_posting_is_rejected():
    with pytest.raises(LedgerError):
        parse_journal("\n2026-12-05 Lonely\n    Assets:Cash   1.00\n")


def test_posting_before_header_is_rejected():
    with pytest.raises(LedgerError):
        parse_journal("    Assets:Cash  1.00\n")


def test_bad_amount_is_rejected():
    with pytest.raises(LedgerError):
        parse_journal("\n2026-12-06 Broken\n    Assets:Cash   abc\n    Income:Other  -abc\n")


def test_commas_and_negative_tokens():
    text = """
2026-12-07 Big
    Assets:Cash   1,250.75
    Income:Salary -1,250.75
"""
    transactions = parse_journal(text)
    assert transactions[0].postings[0].amount == Decimal("1250.75")
    assert transactions[0].is_balanced()
