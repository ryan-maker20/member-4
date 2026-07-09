"""
Mobile Money Transaction Processing System (Queue-Based)
----------------------------------------------------------
BIT 4105 - Data Structures and Algorithms Group Project
Data Structure: Queue (FIFO)

This module implements a queue-based system for managing mobile money
transactions (M-Pesa style): insert, search, update/delete, and process.

Complexity Summary:
    Enqueue (Insert)        : O(1)
    Dequeue (Process)       : O(1)
    Search                  : O(n)
    Update / Delete         : O(n)
    Duplicate check         : O(1) average (via hash set)
"""

from collections import deque
from datetime import datetime
import uuid


class Transaction:
    """Represents a single mobile money transaction."""

    def __init__(self, sender_id, receiver_id, amount, transaction_id=None):
        self.transaction_id = transaction_id or str(uuid.uuid4())[:8]
        self.sender_id = sender_id
        self.receiver_id = receiver_id
        self.amount = amount
        self.timestamp = datetime.now()
        self.status = "PENDING"

    def __repr__(self):
        return (f"Transaction(id={self.transaction_id}, "
                f"sender={self.sender_id}, receiver={self.receiver_id}, "
                f"amount={self.amount}, status={self.status})")


class MobileMoneyQueueSystem:
    """Queue-based transaction processing system."""

    def __init__(self):
        self.transaction_queue = deque()   # FIFO queue of pending transactions
        self.processed_ids = set()         # O(1) duplicate detection
        self.processed_log = []            # history of processed transactions

    # ------------------------------------------------------------------
    # 1. InsertTransaction
    # ------------------------------------------------------------------
    def insert_transaction(self, transaction: Transaction) -> str:
        """Enqueue a new transaction. O(1) average."""
        if transaction.amount <= 0:
            return f"Error: Invalid amount for transaction {transaction.transaction_id}"

        if transaction.transaction_id in self.processed_ids:
            return f"Error: Duplicate transaction {transaction.transaction_id} detected"

        # Also check if it's already sitting in the pending queue
        if any(t.transaction_id == transaction.transaction_id for t in self.transaction_queue):
            return f"Error: Transaction {transaction.transaction_id} already pending"

        self.transaction_queue.append(transaction)
        return f"Success: Transaction {transaction.transaction_id} added to queue"

    # ------------------------------------------------------------------
    # 2. SearchTransaction
    # ------------------------------------------------------------------
    def search_transaction(self, transaction_id: str):
        """Search the pending queue for a transaction. O(n)."""
        for t in self.transaction_queue:
            if t.transaction_id == transaction_id:
                return t
        return None

    # ------------------------------------------------------------------
    # 3. UpdateOrDeleteTransaction
    # ------------------------------------------------------------------
    def update_or_delete_transaction(self, transaction_id: str, action: str = "UPDATE",
                                       new_amount=None) -> str:
        """
        Update or delete a transaction still in the pending queue.
        Requires rebuilding the queue since queues don't support random access. O(n).
        """
        action = action.upper()
        temp_queue = deque()
        found = False

        while self.transaction_queue:
            current = self.transaction_queue.popleft()

            if current.transaction_id == transaction_id:
                found = True
                if action == "DELETE":
                    continue  # drop it, don't re-add
                elif action == "UPDATE":
                    if new_amount is not None:
                        current.amount = new_amount
                    current.status = "UPDATED"
                    temp_queue.append(current)
            else:
                temp_queue.append(current)

        self.transaction_queue = temp_queue

        if found:
            return f"Success: Transaction {transaction_id} {action.lower()}d"
        return f"Error: Transaction {transaction_id} not found"

    # ------------------------------------------------------------------
    # 4. DisplayOrProcessTransactions
    # ------------------------------------------------------------------
    def process_all_transactions(self) -> list:
        """Process (dequeue) all pending transactions in FIFO order. O(n) total."""
        results = []
        while self.transaction_queue:
            transaction = self.transaction_queue.popleft()
            transaction.status = "PROCESSED"
            self.processed_ids.add(transaction.transaction_id)
            self.processed_log.append(transaction)
            results.append(transaction)
        return results

    def display_pending(self):
        """Show all transactions currently waiting in the queue."""
        return list(self.transaction_queue)

    def display_processed(self):
        """Show all transactions that have already been processed."""
        return self.processed_log


# ----------------------------------------------------------------------
# Demo / Dry-run (mirrors the dry-run example in the project report)
# ----------------------------------------------------------------------
if __name__ == "__main__":
    system = MobileMoneyQueueSystem()

    t1 = Transaction(sender_id="0711000001", receiver_id="0722000001", amount=500, transaction_id="T1")
    t2 = Transaction(sender_id="0711000002", receiver_id="0722000002", amount=1200, transaction_id="T2")
    t3 = Transaction(sender_id="0711000003", receiver_id="0722000003", amount=300, transaction_id="T3")

    print(system.insert_transaction(t1))
    print(system.insert_transaction(t2))
    print(system.insert_transaction(t3))

    print("\nPending queue:", system.display_pending())

    print("\nSearching for T2:")
    result = system.search_transaction("T2")
    print(result if result else "Not found")

    print("\nUpdating T2's amount to 1500:")
    print(system.update_or_delete_transaction("T2", action="UPDATE", new_amount=1500))
    print("Pending queue after update:", system.display_pending())

    print("\nProcessing all transactions (FIFO order):")
    processed = system.process_all_transactions()
    for t in processed:
        print(" ->", t)

    print("\nPending queue after processing (should be empty):", system.display_pending())
