"""
Unit tests for the Queue-Based Mobile Money Transaction System.

Run with:
    pytest test_mobile_money_queue.py -v
"""

import pytest
from mobile_money_queue import Transaction, MobileMoneyQueueSystem


@pytest.fixture
def system():
    """Fresh system instance for each test."""
    return MobileMoneyQueueSystem()


@pytest.fixture
def sample_transaction():
    return Transaction(sender_id="0711000001", receiver_id="0722000001",
                        amount=500, transaction_id="T1")


# ----------------------------------------------------------------------
# InsertTransaction tests
# ----------------------------------------------------------------------

def test_insert_valid_transaction(system, sample_transaction):
    result = system.insert_transaction(sample_transaction)
    assert "Success" in result
    assert len(system.display_pending()) == 1


def test_insert_rejects_negative_amount(system):
    bad_txn = Transaction(sender_id="A", receiver_id="B", amount=-50, transaction_id="T2")
    result = system.insert_transaction(bad_txn)
    assert "Error" in result
    assert len(system.display_pending()) == 0


def test_insert_rejects_zero_amount(system):
    bad_txn = Transaction(sender_id="A", receiver_id="B", amount=0, transaction_id="T3")
    result = system.insert_transaction(bad_txn)
    assert "Error" in result


def test_insert_rejects_duplicate_in_pending_queue(system, sample_transaction):
    system.insert_transaction(sample_transaction)
    duplicate = Transaction(sender_id="X", receiver_id="Y", amount=999, transaction_id="T1")
    result = system.insert_transaction(duplicate)
    assert "Error" in result
    assert len(system.display_pending()) == 1  # still just the original


def test_insert_rejects_duplicate_already_processed(system, sample_transaction):
    system.insert_transaction(sample_transaction)
    system.process_all_transactions()

    duplicate = Transaction(sender_id="X", receiver_id="Y", amount=999, transaction_id="T1")
    result = system.insert_transaction(duplicate)
    assert "Error" in result
    assert "Duplicate" in result


def test_fifo_order_preserved_on_insert(system):
    t1 = Transaction("A", "B", 100, "T1")
    t2 = Transaction("A", "B", 200, "T2")
    t3 = Transaction("A", "B", 300, "T3")

    system.insert_transaction(t1)
    system.insert_transaction(t2)
    system.insert_transaction(t3)

    pending = system.display_pending()
    assert [t.transaction_id for t in pending] == ["T1", "T2", "T3"]


# ----------------------------------------------------------------------
# SearchTransaction tests
# ----------------------------------------------------------------------

def test_search_finds_existing_transaction(system, sample_transaction):
    system.insert_transaction(sample_transaction)
    found = system.search_transaction("T1")
    assert found is not None
    assert found.transaction_id == "T1"


def test_search_returns_none_for_missing_transaction(system):
    result = system.search_transaction("DOES_NOT_EXIST")
    assert result is None


def test_search_does_not_find_processed_transaction(system, sample_transaction):
    system.insert_transaction(sample_transaction)
    system.process_all_transactions()
    # Once processed, it's no longer in the pending queue
    result = system.search_transaction("T1")
    assert result is None


# ----------------------------------------------------------------------
# UpdateOrDeleteTransaction tests
# ----------------------------------------------------------------------

def test_update_changes_amount_and_status(system, sample_transaction):
    system.insert_transaction(sample_transaction)
    result = system.update_or_delete_transaction("T1", action="UPDATE", new_amount=1500)
    assert "Success" in result

    updated = system.search_transaction("T1")
    assert updated.amount == 1500
    assert updated.status == "UPDATED"


def test_update_nonexistent_transaction_returns_error(system):
    result = system.update_or_delete_transaction("GHOST", action="UPDATE", new_amount=100)
    assert "Error" in result


def test_delete_removes_transaction_from_queue(system, sample_transaction):
    system.insert_transaction(sample_transaction)
    result = system.update_or_delete_transaction("T1", action="DELETE")
    assert "Success" in result
    assert system.search_transaction("T1") is None
    assert len(system.display_pending()) == 0


def test_update_preserves_order_of_other_transactions(system):
    t1 = Transaction("A", "B", 100, "T1")
    t2 = Transaction("A", "B", 200, "T2")
    t3 = Transaction("A", "B", 300, "T3")
    for t in (t1, t2, t3):
        system.insert_transaction(t)

    system.update_or_delete_transaction("T2", action="UPDATE", new_amount=250)

    pending = system.display_pending()
    assert [t.transaction_id for t in pending] == ["T1", "T2", "T3"]
    assert system.search_transaction("T2").amount == 250


def test_delete_preserves_order_of_remaining_transactions(system):
    t1 = Transaction("A", "B", 100, "T1")
    t2 = Transaction("A", "B", 200, "T2")
    t3 = Transaction("A", "B", 300, "T3")
    for t in (t1, t2, t3):
        system.insert_transaction(t)

    system.update_or_delete_transaction("T2", action="DELETE")

    pending = system.display_pending()
    assert [t.transaction_id for t in pending] == ["T1", "T3"]


# ----------------------------------------------------------------------
# DisplayOrProcessTransactions tests
# ----------------------------------------------------------------------

def test_process_all_transactions_empties_queue(system, sample_transaction):
    system.insert_transaction(sample_transaction)
    system.process_all_transactions()
    assert len(system.display_pending()) == 0


def test_process_all_transactions_marks_status_processed(system, sample_transaction):
    system.insert_transaction(sample_transaction)
    processed = system.process_all_transactions()
    assert all(t.status == "PROCESSED" for t in processed)


def test_process_maintains_fifo_order(system):
    t1 = Transaction("A", "B", 100, "T1")
    t2 = Transaction("A", "B", 200, "T2")
    t3 = Transaction("A", "B", 300, "T3")
    for t in (t1, t2, t3):
        system.insert_transaction(t)

    processed = system.process_all_transactions()
    assert [t.transaction_id for t in processed] == ["T1", "T2", "T3"]


def test_process_adds_to_processed_log(system, sample_transaction):
    system.insert_transaction(sample_transaction)
    system.process_all_transactions()
    assert len(system.display_processed()) == 1
    assert system.display_processed()[0].transaction_id == "T1"


def test_process_empty_queue_returns_empty_list(system):
    result = system.process_all_transactions()
    assert result == []


# ----------------------------------------------------------------------
# End-to-end scenario test (mirrors the dry-run in the project report)
# ----------------------------------------------------------------------

def test_full_dry_run_scenario(system):
    t1 = Transaction("0711000001", "0722000001", 500, "T1")
    t2 = Transaction("0711000002", "0722000002", 1200, "T2")
    t3 = Transaction("0711000003", "0722000003", 300, "T3")

    assert "Success" in system.insert_transaction(t1)
    assert "Success" in system.insert_transaction(t2)
    assert "Success" in system.insert_transaction(t3)

    assert system.search_transaction("T2").amount == 1200

    system.update_or_delete_transaction("T2", action="UPDATE", new_amount=1500)
    assert system.search_transaction("T2").amount == 1500

    processed = system.process_all_transactions()
    assert [t.transaction_id for t in processed] == ["T1", "T2", "T3"]
    assert len(system.display_pending()) == 0
    assert len(system.display_processed()) == 3
