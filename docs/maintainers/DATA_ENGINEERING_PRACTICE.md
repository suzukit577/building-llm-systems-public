# Saving, rerunning and recovering model runs

[日本語](../ja/maintainers/DATA_ENGINEERING_PRACTICE.md) · [Documentation](../README.md)

## Scope and data contract

These procedures cover observations saved in SQLite from optional live runs. Fixed design experiments require no database. See [setup](../GETTING_STARTED.md) for startup and file locations, [SQL conventions](SQL_STYLE.md) for columns, timestamps and transactions and [security](../SECURITY.md) for external transfers and retention.

Each row represents one model response. `id` is the primary key and `batch_id` groups sequential runs. `ExperimentRun` stores input, output, model, instruction hash, response format, completion status, token counts, latency in milliseconds and creation time. A `request_id` or the instruction hash on older data may be missing. Keep `incomplete` separate from `completed` in success counts.

`models/records.py` and `infrastructure/database.py` define the storage format. `infrastructure/run_repository.py` owns reads and writes. Types and database constraints cannot guarantee the truth of generated content. Verify with fictional input only. Keep actual inputs and outputs out of Git and failure logs.

## Reruns and partial failures

- Records are append-only. Reinserting an `id` violates the primary key. There is no API for overwriting a record with a correction.
- Repeating a call with the same input creates another observation and incurs another charge. There is no guarantee of equivalent results or protection against duplicate billing.
- The workflow saves responses individually. If a later call fails, saved rows remain. There is no batch-wide rollback.
- An exception within a `connect` transaction rolls back writes in that transaction and closes the connection. Previously committed rows remain.
- If execution stops after receiving a response but before saving it, there is no automatic reconciliation or resend. Inspect history and the count saved. Do not count an unsaved response as success. Decide whether to incur the cost of another run.

## Recovery

1. Check the error and saved count, then stop execution. Identify the database and code revision before retrying.
2. To preserve the database, stop writes and take a consistent SQLite backup. Copying only the main file in WAL mode cannot establish recoverability.
3. Reproduce the cause in a temporary database. Compare the existing schema with available migrations. Never guess how to rewrite an unknown schema.
4. After recovery, reread the record count, statuses and affected batch. This procedure guarantees neither automatic recovery nor uninterrupted service.

## Verification with synthetic input

```sh
uv run --cache-dir .uv-cache pytest tests/python/test_database.py tests/python/test_openai_runner.py tests/python/test_api.py
npm run check
git diff --check
```

`test_connect_rolls_back_failed_transaction_and_keeps_committed_rows` checks an exception during a save, retention of existing rows and reconnection. Workflow tests verify that earlier results persist after a later call fails. These checks exclude live API calls, power loss and restoration of a real database.

For a comprehension check, ask the participant to explain the difference between one row and a batch, why a repeated call can yield another result and how to assess a stop between response and save. Record their explanation separately from test success.

## Resuming and retrying travel claims

`models/expense.py` defines the record. `infrastructure/expense_repository.py` owns the write conditions. Schema 3 stores the retrieved evidence and latest checkpoint per run. Durations use milliseconds and amounts use yen. Inference happens outside the transaction. Two requests can run inference concurrently. If a competing request saves first, the stale write returns 409. Approval rechecks the prior state and commits the mock claim in the same transaction.

Reload the same ID after a failure. Retrying a completed step returns the saved run. The next incomplete step may require another call. A new search starts a separate run outside the first run’s duplicate protection. See `tests/python/test_expenses.py` and `tests/e2e/expense.spec.ts`.
