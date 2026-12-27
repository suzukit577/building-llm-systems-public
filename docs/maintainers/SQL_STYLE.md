# SQLite conventions

[日本語](../ja/maintainers/SQL_STYLE.md) · [Documentation](../README.md)

## Purpose

These are the SQL conventions for Building LLM Systems. They cover safe use of Python’s standard `sqlite3` module and help reviewers inspect SQL structure, runtime values, row granularity, timestamps, stored data and transaction boundaries.

## Scope

- SQLite connections, schema and repositories in `src/building_llm_systems/infrastructure/`
- Tests of SQLite behavior
- Model runs saved in `data/app.db`

## Separate values from SQL

Pass runtime values as a sequence for `sqlite3` placeholders (`?`).

```python
query_select_runs = """
    SELECT
      id, chapter_slug, model, created_at
    FROM experiment_runs
    WHERE chapter_slug = ?
    ORDER BY created_at DESC
    LIMIT ?
"""
rows = connection.execute(query_select_runs, (chapter_slug, limit)).fetchall()
```

- Never embed values with f-strings, `str.format()`, concatenation or `%`.
- Placeholders cannot bind table names, column names, sort directions or operators. Choose fixed SQL or map through an allowlist in code.
- Prefer designs that avoid dynamic identifiers.
- Store multiline or reusable SQL in descriptively named variables of the form `query_<action>_<target>`.
- Short fixed `PRAGMA` statements, transaction controls and simple query literals may run directly if they contain no runtime data.

`tests/python/test_sql_policy.py` detects SQL built with f-strings, concatenation, format calls and similar expressions passed to `execute()`, `executemany()` or `executescript()`. It also detects `?` placeholders without parameters. Review identifiers, row granularity and transaction semantics manually too.

## Schema and row granularity

| Table | One row represents | Key |
| --- | --- | --- |
| `expense_runs` | Latest checkpoint for a claim, including settings, matches, up to six observations and decision | `id` |
| `mock_claims` | Amount in yen recorded on approval of one mock submission | `run_id` is both primary and foreign key |
| `experiment_runs` | One model request the provider marked complete or incomplete | `id` |

- Explicitly select columns required by the repository contract. Avoid `SELECT *` in new queries and switch existing queries to explicit columns when editing them.
- List target columns in `INSERT`.
- Preserve `NOT NULL`, `CHECK` and `PRIMARY KEY` as persistence invariants alongside application validation.
- Define the schema in `infrastructure/database.py`. For incompatible changes, provide a migration or explicit recreation procedure along with regression tests.

## Timestamps, units and nulls

- Store `created_at` and `updated_at` as ISO 8601 strings from timezone-aware UTC `datetime` values.
- Store `latency_ms` in milliseconds and token counts as counts. Never mix units in a column.
- Use `NULL` for absent values. Neither an empty string nor `0` represents an unobserved value.
- Save `request_id` only when the provider returns it. Never save API keys, Authorization headers or raw SDK objects.

## Transactions, connections and persistence

- Open a short-lived connection per repository operation. Use a context manager for commit, rollback and close.
- Put statements protecting the same invariant in one transaction.
- Keep OpenAI calls and long-running work outside transactions.
- Enable foreign keys and use WAL for competing local single-user reads and writes. Reevaluate SQLite assumptions before adding multiple processes or users.
- Keep `data/app.db` and its `-wal` and `-shm` files out of Git. Apply the same sensitivity, retention and deletion policies as to model input and output.

## Review checklist

1. Are SQL and runtime values separate?
2. Do row meaning, key and selected columns match the repository contract?
3. Are timestamps, units and `NULL` semantics preserved across storage?
4. Does each transaction match an application invariant and exclude external I/O?
5. Does the schema change account for existing databases and tests?
6. Could queries, parameters or error logs expose model input, output or request IDs?

## References

- [Python `sqlite3`](https://docs.python.org/3/library/sqlite3.html)
- [Python Database API Specification v2.0](https://peps.python.org/pep-0249/)
- [SQLite Transaction](https://www.sqlite.org/lang_transaction.html)
