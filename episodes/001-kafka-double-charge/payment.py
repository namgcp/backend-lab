"""Local wallet debit. All amounts are integer VND; no bank/payment API is called."""
import os

import psycopg

DSN = os.environ.get("DATABASE_URL", "postgresql://lab:lab-local-only@localhost:15432/payments")


def setup():
    with psycopg.connect(DSN) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                account_id TEXT PRIMARY KEY,
                balance BIGINT NOT NULL CHECK (balance >= 0)
            );
            CREATE TABLE IF NOT EXISTS charges (
                id BIGSERIAL PRIMARY KEY,
                account_id TEXT NOT NULL REFERENCES accounts(account_id),
                payment_id TEXT NOT NULL,
                amount BIGINT NOT NULL CHECK (amount > 0)
            );
            CREATE TABLE IF NOT EXISTS processed_payments (
                payment_id TEXT PRIMARY KEY,
                account_id TEXT NOT NULL REFERENCES accounts(account_id),
                amount BIGINT NOT NULL CHECK (amount > 0)
            );
        """)


def create_account(account_id):
    with psycopg.connect(DSN) as db:
        db.execute("INSERT INTO accounts VALUES (%s, 1000000)", (account_id,))


def state(account_id):
    with psycopg.connect(DSN) as db:
        balance = db.execute("SELECT balance FROM accounts WHERE account_id=%s", (account_id,)).fetchone()[0]
        count = db.execute("SELECT count(*) FROM charges WHERE account_id=%s", (account_id,)).fetchone()[0]
        keys = db.execute("SELECT count(*) FROM processed_payments WHERE account_id=%s", (account_id,)).fetchone()[0]
    return {"balance_vnd": balance, "charge_count": count, "dedupe_count": keys}


def charge(command, safe, before_commit=None):
    payment_id, account_id, amount = (command[k] for k in ("payment_id", "account_id", "amount"))
    if type(amount) is not int or amount <= 0:
        raise ValueError("amount must be a positive integer VND")
    # The connection context commits ALL operations together, or rolls ALL back.
    with psycopg.connect(DSN) as db:
        if safe:
            inserted = db.execute(
                """INSERT INTO processed_payments
                     (payment_id, account_id, amount)
                   VALUES (%s, %s, %s)
                   ON CONFLICT (payment_id) DO NOTHING
                   RETURNING payment_id""",
                (payment_id, account_id, amount),
            ).fetchone()
            if inserted is None:
                original = db.execute(
                    "SELECT account_id, amount FROM processed_payments WHERE payment_id=%s",
                    (payment_id,),
                ).fetchone()
                if original != (account_id, amount):
                    raise ValueError("idempotency key reused with a different payload")
                return "duplicate_skipped"
        updated = db.execute(
            "UPDATE accounts SET balance=balance-%s WHERE account_id=%s AND balance >= %s RETURNING balance",
            (amount, account_id, amount),
        ).fetchone()
        if updated is None:
            raise ValueError("account missing or insufficient funds")
        db.execute(
            "INSERT INTO charges(account_id, payment_id, amount) VALUES (%s, %s, %s)",
            (account_id, payment_id, amount),
        )
        if before_commit:
            before_commit()
    return "charged"
