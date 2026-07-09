# Mobile Money Transaction Processing System (Queue-Based)

**Course:** BIT 4105 – Data Structures and Algorithms
**Project:** Group Design & Analysis Project — Mobile Money Transaction Processing
**Data Structure Proposed:** Queue (FIFO)

## Overview

This repository contains a proof-of-concept Python implementation supporting our group's
design and analysis of a **queue-based approach** to processing mobile money transactions
(M-Pesa style deposits, withdrawals, and transfers).

> **Note:** Per the project brief, a complete production software system is not required.
> This code exists to demonstrate and validate the design decisions, pseudocode, and
> complexity analysis presented in our written report — not as a deployable system.

## Why a Queue?

Mobile money transactions arrive continuously and are naturally processed in the order
they're received (first submitted, first processed). A FIFO queue models this behavior
directly, making it a strong candidate for the **transaction processing/scheduling**
component of the system.

## Features Implemented

| Operation | Method | Complexity |
|---|---|---|
| Insert transaction | `insert_transaction()` | O(1) avg |
| Search transaction | `search_transaction()` | O(n) |
| Update / delete transaction | `update_or_delete_transaction()` | O(n) |
| Process all transactions | `process_all_transactions()` | O(n) total, O(1) per dequeue |

Duplicate detection is handled via a hash set (`processed_ids`) for O(1) average lookup.

## Merits & Limitations (Summary)

**Merits:** O(1) enqueue/dequeue, fair FIFO ordering, simple to implement, naturally
buffers bursts of incoming transactions.

**Limitations:** O(n) search and update/delete since queues don't support random access;
no built-in prioritization (can't push urgent transactions ahead of the line).

Full complexity analysis, merits/limitations discussion, and transaction-level evaluation
(1,000 / 10,000+ / 1,000,000+) are covered in the accompanying project report.

## Project Structure

```
.
├── mobile_money_queue.py   # Core implementation (Transaction + MobileMoneyQueueSystem)
├── test_mobile_money_queue.py  # Unit tests
└── README.md
```

## Running the Demo

```bash
python3 mobile_money_queue.py
```

This runs a dry-run scenario: inserting three sample transactions, searching for one,
updating one, and processing the full queue in FIFO order.

## Running the Tests

```bash
pip install pytest
pytest test_mobile_money_queue.py -v
```

## Possible Improvements (Scalability Discussion)

At larger transaction volumes (10,000+ and especially 1,000,000+), a single in-memory
queue becomes a bottleneck. Improvements discussed in our report include:

- Pairing the queue with a **hash table** indexed by transaction ID for O(1) search
- Introducing a **priority queue** layer for urgent/high-value transactions
- **Sharding** queues by region, agent, or transaction type
- **Batch processing** to improve throughput
- Moving toward a **distributed message queue** architecture (conceptually similar to
  Kafka/RabbitMQ) for very large scale

## Group Information

- Course: BIT 4105 – Data Structures and Algorithms
- Problem Area: Mobile Money Transaction Processing
- Proposed Data Structure (this member): Queue
