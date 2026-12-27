"""One-record worker. Crash injection is a real abrupt process exit, without close()."""
import argparse
import json
import os
import time

from confluent_kafka import Consumer, TopicPartition
from payment import charge, state

BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "127.0.0.1:19092")


def config(group):
    return {
        "bootstrap.servers": BOOTSTRAP,
        "group.id": group,
        "enable.auto.commit": False,
        "enable.auto.offset.store": False,
        "auto.offset.reset": "earliest",
        "session.timeout.ms": 6000,
        "heartbeat.interval.ms": 1000,
    }


def emit(event, **fields):
    print(json.dumps({"event": event, **fields}, ensure_ascii=False), flush=True)


def work(args):
    c = Consumer(config(args.group))
    c.subscribe([args.topic])
    deadline = time.monotonic() + 60
    try:
        while time.monotonic() < deadline:
            msg = c.poll(1)
            if msg is None:
                continue
            if msg.error():
                raise RuntimeError(str(msg.error()))
            command = json.loads(msg.value())
            record = {"topic": msg.topic(), "partition": msg.partition(), "offset": msg.offset()}
            emit("received", **record, **command)

            def crash_inside_db():
                emit("crash_before_db_commit", **record)
                os._exit(23)

            result = charge(command, safe=args.mode == "safe", before_commit=crash_inside_db if args.crash == "before-db-commit" else None)
            emit("db_committed", result=result, **state(command["account_id"]), **record)
            if args.crash == "after-db-commit":
                emit("crash_before_offset_commit", **record)
                os._exit(23)
            # Kafka stores the NEXT offset, only after the DB transaction succeeded.
            c.commit(offsets=[TopicPartition(msg.topic(), msg.partition(), msg.offset() + 1)], asynchronous=False)
            emit("offset_committed", next_offset=msg.offset() + 1, **record)
            return
        raise TimeoutError("No record received within 60s")
    finally:
        c.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", required=True)
    parser.add_argument("--group", required=True)
    parser.add_argument("--mode", choices=["unsafe", "safe"], required=True)
    parser.add_argument("--crash", choices=["after-db-commit", "before-db-commit"])
    work(parser.parse_args())
