import json
import math
from collections import Counter
from pathlib import Path

from app.core.config import LOGS_DIR


def calculate_metrics(log_path: Path | None = None) -> dict:
    if log_path is None:
        log_path = LOGS_DIR / "assistant.jsonl"

    if not log_path.exists():
        return {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "success_rate": 0.0,
            "failure_rate": 0.0,
            "average_latency_ms": 0.0,
            "p95_latency_ms": 0.0,
            "routes": {},
            "invalid_log_lines": 0,
        }

    records = []
    invalid_lines = 0

    # Include rotated logs, oldest first.
    paths = [
        log_path.with_name(log_path.name + f".{i}")
        for i in range(3, 0, -1)
    ]
    paths.append(log_path)

    for path in paths:
        if not path.exists():
            continue

        with path.open("r", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue

                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    invalid_lines += 1
                    continue

                if not isinstance(record, dict):
                    invalid_lines += 1
                    continue

                if record.get("event") not in (
                    "assistant_request",
                    "assistant_request_failed",
                ):
                    continue

                duration = record.get("duration_ms")
                success = record.get("success")

                if (
                    type(success) is not bool
                    or type(duration) not in (int, float)
                    or not math.isfinite(duration)
                    or duration < 0
                ):
                    invalid_lines += 1
                    continue

                records.append(record)

    total = len(records)
    successful = sum(
        record["success"] is True
        for record in records
    )
    failed = total - successful

    durations = sorted(
        record["duration_ms"]
        for record in records
    )

    if durations:
        average = sum(durations) / len(durations)
        p95_index = math.ceil(0.95 * len(durations)) - 1
        p95 = durations[p95_index]
    else:
        average = 0.0
        p95 = 0.0

    routes = Counter(
        record.get("route", "unknown")
        for record in records
    )

    return {
        "total_requests": total,
        "successful_requests": successful,
        "failed_requests": failed,
        "success_rate": round(successful / total * 100, 2)
        if total else 0.0,
        "failure_rate": round(failed / total * 100, 2)
        if total else 0.0,
        "average_latency_ms": round(average, 2),
        "p95_latency_ms": round(p95, 2),
        "routes": dict(routes),
        "invalid_log_lines": invalid_lines,
    }
