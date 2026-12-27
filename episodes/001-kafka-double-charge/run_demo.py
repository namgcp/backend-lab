"""Run real Kafka + PostgreSQL cases; save measured evidence for the video."""
import json
from pathlib import Path
import subprocess
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from confluent_kafka import Consumer, Producer, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic
from consumer import BOOTSTRAP, config
from payment import charge, create_account, setup, state

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "artifacts"
RUN = uuid.uuid4().hex[:10]
checks = []


def check(condition, label):
    if not condition:
        raise AssertionError(label)
    checks.append(label)
    print(f"PASS {label}", flush=True)


def offset(topic, group):
    c = Consumer(config(group))
    try:
        return c.committed([TopicPartition(topic, 0)], timeout=15)[0].offset
    finally:
        c.close()


def send(topic, command):
    errors = []
    p = Producer({"bootstrap.servers": BOOTSTRAP, "enable.idempotence": True})
    p.produce(topic, key=command["payment_id"], value=json.dumps(command), on_delivery=lambda err, msg: errors.append(str(err)) if err else None)
    if p.flush(20) or errors:
        raise RuntimeError(f"Producer failed: {errors}")


def worker(topic, group, mode, crash=None, expected=0):
    cmd = [sys.executable, str(ROOT / "consumer.py"), "--topic", topic, "--group", group, "--mode", mode]
    if crash:
        cmd += ["--crash", crash]
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=90)
    print(result.stdout, end="", flush=True)
    if result.returncode != expected:
        raise RuntimeError(f"Worker exit {result.returncode}, expected {expected}: {result.stderr}")
    return [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]


def new_case(label):
    topic = f"ep001-{RUN}-{label}"
    group = f"{topic}-consumer"
    command = {"payment_id": f"payment-{RUN}-{label}", "account_id": f"wallet-{RUN}-{label}", "amount": 100000}
    create_account(command["account_id"])
    admin = AdminClient({"bootstrap.servers": BOOTSTRAP})
    for future in admin.create_topics([NewTopic(topic, num_partitions=1, replication_factor=1)]).values():
        future.result(timeout=20)
    # Set a durable, known checkpoint of 0 before the first consumption.
    c = Consumer(config(group))
    try:
        c.assign([TopicPartition(topic, 0, 0)])
        c.commit(offsets=[TopicPartition(topic, 0, 0)], asynchronous=False)
    finally:
        c.close()
    send(topic, command)
    return topic, group, command


def snapshot(topic, group, command):
    return {**state(command["account_id"]), "committed_next_offset": offset(topic, group)}


def main():
    setup()
    evidence = {"run_id": RUN, "started_at": datetime.now(timezone.utc).isoformat(), "infrastructure": {"kafka": "apache/kafka:4.1.0", "database": "postgres:17-alpine"}, "cases": {}}
    for mode in ("unsafe", "safe"):
        print(f"\n=== {mode.upper()} ===", flush=True)
        topic, group, command = new_case(mode)
        before = snapshot(topic, group, command)
        first = worker(topic, group, mode, "after-db-commit", expected=23)
        crashed = snapshot(topic, group, command)
        second = worker(topic, group, mode)
        restarted = snapshot(topic, group, command)
        check(crashed["balance_vnd"] == 900000 and crashed["committed_next_offset"] == 0, f"{mode}: debit persisted, Kafka checkpoint still 0")
        ids = [(events[0]["topic"], events[0]["partition"], events[0]["offset"], events[0]["payment_id"]) for events in (first, second)]
        check(ids[0] == ids[1], f"{mode}: SAME Kafka record replayed after process restart")
        expected_charges = 2 if mode == "unsafe" else 1
        check(restarted["charge_count"] == expected_charges and restarted["balance_vnd"] == 1000000 - expected_charges * 100000, f"{mode}: expected durable balance and charge count")
        check(restarted["committed_next_offset"] == 1, f"{mode}: checkpoint advanced to 1 after success")
        evidence["cases"][mode] = {"command": command, "topic": topic, "group": group, "before": before, "after_crash": crashed, "after_restart": restarted, "first_process": first, "second_process": second}
        if mode == "safe":
            send(topic, command)  # SAME business request at a DIFFERENT Kafka offset.
            third = worker(topic, group, mode)
            check(third[0]["offset"] == 1 and state(command["account_id"])["charge_count"] == 1, "safe: duplicate business payment at NEW offset still skipped")
            evidence["cases"][mode]["republished_process"] = third

    topic, group, command = new_case("rollback")
    worker(topic, group, "safe", "before-db-commit", expected=23)
    rolled_back = snapshot(topic, group, command)
    check(rolled_back == {"balance_vnd": 1000000, "charge_count": 0, "dedupe_count": 0, "committed_next_offset": 0}, "crash INSIDE DB transaction rolls back key AND debit")
    worker(topic, group, "safe")
    check(state(command["account_id"])["balance_vnd"] == 900000, "retry after DB rollback applies payment once")
    evidence["cases"]["rollback"] = {"after_crash": rolled_back, "after_restart": snapshot(topic, group, command)}

    concurrent = {"payment_id": f"payment-{RUN}-concurrent", "account_id": f"wallet-{RUN}-concurrent", "amount": 100000}
    create_account(concurrent["account_id"])
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: charge(concurrent, safe=True), range(8)))
    check(results.count("charged") == 1 and state(concurrent["account_id"])["balance_vnd"] == 900000, "8 concurrent DB requests: exactly one debit")
    try:
        charge({**concurrent, "amount": 200000}, safe=True)
    except ValueError as exc:
        check("different payload" in str(exc), "reject idempotency key reused with changed amount")
    else:
        raise AssertionError("Changed payload was accepted")
    check(state(concurrent["account_id"])["balance_vnd"] == 900000, "rejected payload leaves balance unchanged")
    evidence["cases"]["concurrency"] = {"results": results, "final": state(concurrent["account_id"])}
    evidence["checks"] = checks
    evidence["finished_at"] = datetime.now(timezone.utc).isoformat()
    OUT.mkdir(exist_ok=True)
    (OUT / "evidence.json").write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n")
    print(f"\n{len(checks)} checks passed. Evidence: {OUT / 'evidence.json'}", flush=True)


if __name__ == "__main__":
    main()
