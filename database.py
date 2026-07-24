import csv
import os
from datetime import datetime

from config import PRICE_PER_MILLION_TOKEN, PRICING


DATA_FILE = "data/token_history.txt"
CSV_FILE = "data/token_history.csv"
BENCHMARK_FILE = "data/benchmark_history.txt"


def calculate_cost(provider, input_tokens, output_tokens, total_tokens=None):
    pricing = PRICING.get(provider)

    if not pricing:
        return ((total_tokens or 0) / 1_000_000) * PRICE_PER_MILLION_TOKEN

    return (
        (input_tokens / 1_000_000) * pricing["input_per_million"]
        + (output_tokens / 1_000_000) * pricing["output_per_million"]
    )


def load_history():
    if not os.path.exists(DATA_FILE):
        return []

    with open(
        DATA_FILE,
        "r",
        encoding="utf-8"
    ) as file:
        return file.readlines()


def parse_record(line):
    parts = line.strip().split(",")

    try:
        if len(parts) == 2:
            timestamp, total_tokens = parts
            total_tokens = int(total_tokens)
            return {
                "timestamp": timestamp,
                "provider": "Unknown",
                "model": "",
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": total_tokens,
                "cost": calculate_cost("Unknown", 0, 0, total_tokens),
            }

        if len(parts) == 3:
            timestamp, provider, total_tokens = parts
            total_tokens = int(total_tokens)
            return {
                "timestamp": timestamp,
                "provider": provider,
                "model": "",
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": total_tokens,
                "cost": calculate_cost(provider, 0, 0, total_tokens),
            }

        if len(parts) == 7:
            timestamp, provider, model, input_tokens, output_tokens, total_tokens, cost = parts
            return {
                "timestamp": timestamp,
                "provider": provider,
                "model": model,
                "input_tokens": int(input_tokens),
                "output_tokens": int(output_tokens),
                "total_tokens": int(total_tokens),
                "cost": float(cost),
            }
    except ValueError:
        return None

    return None


def save_record(usage):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    provider = usage["provider"]
    model = usage["model"]
    input_tokens = int(usage["input_tokens"])
    output_tokens = int(usage["output_tokens"])
    total_tokens = int(usage["total_tokens"])
    cost = calculate_cost(provider, input_tokens, output_tokens, total_tokens)

    os.makedirs(
        os.path.dirname(DATA_FILE),
        exist_ok=True
    )

    with open(
        DATA_FILE,
        "a",
        encoding="utf-8"
    ) as file:
        file.write(
            f"{timestamp},{provider},{model},{input_tokens},{output_tokens},{total_tokens},{cost:.10f}\n"
        )


def get_records(provider=None, limit=None):
    records = []

    for line in load_history():
        record = parse_record(line)

        if not record:
            continue

        if provider and record["provider"] != provider:
            continue

        records.append(record)

    records.reverse()

    if limit:
        return records[:limit]

    return records


def get_stats(provider=None):
    records = get_records(provider)
    total = sum(record["total_tokens"] for record in records)
    count = len(records)
    cost = sum(record["cost"] for record in records)

    return total, count, cost


def get_today_stats(provider=None):
    today = datetime.now().strftime("%Y-%m-%d")
    records = [
        record
        for record in get_records(provider)
        if record["timestamp"].startswith(today)
    ]
    total = sum(record["total_tokens"] for record in records)
    count = len(records)
    cost = sum(record["cost"] for record in records)

    return total, count, cost


def export_records_to_csv(path=CSV_FILE):
    records = list(reversed(get_records()))
    os.makedirs(
        os.path.dirname(path),
        exist_ok=True
    )

    with open(
        path,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "timestamp",
                "provider",
                "model",
                "input_tokens",
                "output_tokens",
                "total_tokens",
                "cost",
            ]
        )
        writer.writeheader()
        writer.writerows(records)

    return path, len(records)


def save_benchmark_result(result):
    os.makedirs(
        os.path.dirname(BENCHMARK_FILE),
        exist_ok=True
    )

    with open(
        BENCHMARK_FILE,
        "a",
        encoding="utf-8"
    ) as file:
        file.write(
            "{timestamp},{provider},{status},{latency_ms},{total_tokens},{cost:.10f},{message}\n".format(
                timestamp=result["timestamp"],
                provider=result["provider"],
                status=result["status"],
                latency_ms=result["latency_ms"],
                total_tokens=result["total_tokens"],
                cost=result["cost"],
                message=result["message"].replace(",", " "),
            )
        )
