"""Conservative local request budgets, not a provider remaining-quota meter.

Production writers share a GitHub concurrency group. Reserve before sending so
failed responses count too. A runner crash can lose uncommitted reservations.
"""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import os

from .utils import atomic_write_json, load_json


class CapacityStopped(RuntimeError):
    def __init__(self, message, *, scope="shared"):
        super().__init__(message)
        self.scope = scope


def is_daily_quota_error(exc):
    text = str(exc).lower()
    return any(word in text for word in ("requestsperday", "per_day", "per day", "daily quota")) and any(
        word in text for word in ("429", "exhausted", "quota"))


def reserve(model: str, now=None, *, check_only=False, minimum_requests=1):
    configured = os.getenv("FFW_CAPACITY_PATH")
    if not configured:
        return None
    now = now or datetime.now(timezone.utc)
    day = now.astimezone(ZoneInfo("America/Los_Angeles")).date().isoformat()
    path = Path(configured)
    ledger = load_json(path, {"schema_version": 1, "days": {}})
    models = ledger["days"].setdefault(day, {})
    if model not in models:
        # Bootstrap from retained observations, including calls made earlier on
        # the rollout day. Subsequent reservations are the authoritative count.
        count, daily_exhausted = 0, False
        for attempt in (path.parent / "attempts").glob("*.json"):
            for event in load_json(attempt, {}).get("events", []):
                if event.get("event") != "model_call" or event.get("model") != model:
                    continue
                stamp = event.get("timestamp")
                if not stamp or datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(ZoneInfo("America/Los_Angeles")).date().isoformat() != day:
                    continue
                count += 1
                message = event.get("message", "").lower()
                daily_exhausted |= any(s in message for s in ("requestsperday", "per_day", "daily quota"))
        models[model] = {"requests": count, "daily_exhausted": daily_exhausted}
    bucket = models[model]
    optional = os.getenv("FFW_OPTIONAL_WORK", "").lower() == "true"
    limit = int(os.getenv("FFW_REQUEST_DAILY_BUDGET", "48"))
    reserve_count = int(os.getenv("FFW_PRIMARY_REQUEST_RESERVE", "16")) if optional else 0
    if limit <= 0 or reserve_count < 0:
        raise ValueError("Invalid request budget configuration")
    until = bucket.get("blocked_until")
    if bucket.get("daily_exhausted"):
        raise CapacityStopped("Shared capacity stop: provider limit observed; no further requests permitted.", scope="quota")
    if until and datetime.fromisoformat(until) > now:
        raise CapacityStopped("Shared capacity stop: provider limit observed; no further requests permitted.", scope="model")
    if minimum_requests < 1:
        raise ValueError("Minimum request estimate must be positive")
    if bucket["requests"] + minimum_requests > max(0, limit - reserve_count):
        raise CapacityStopped(f"Shared capacity stop: configured request budget insufficient ({max(0, limit - reserve_count - bucket['requests'])} available; {minimum_requests} required).")
    run_id = os.getenv("GITHUB_RUN_ID", "local")
    run = bucket.setdefault("runs", {}).setdefault(run_id, {"requests": 0})
    if optional:
        # A fallback is still work in the same run. GitHub run IDs are unique
        # across Pacific days, so neither changing models nor crossing midnight
        # may renew this cap. Local invocations retain the existing daily scope.
        run_days = ledger["days"].values() if os.getenv("GITHUB_RUN_ID") else [models]
        run_requests = sum(record.get("runs", {}).get(run_id, {}).get("requests", 0)
                           for daily_models in run_days for record in daily_models.values())
        if run_requests + minimum_requests > int(os.getenv("FFW_OPTIONAL_RUN_REQUEST_BUDGET", "16")):
            raise CapacityStopped("Shared capacity stop: optional run request budget reached.")
    if check_only:
        return None
    bucket["requests"] += 1
    run["requests"] += 1
    atomic_write_json(path, ledger)
    return path, day, model


def record_failure(ticket, exc, now=None):
    if ticket is None:
        return
    path, day, model = ticket
    ledger = load_json(path, {})
    bucket = ledger["days"][day][model]
    text = str(exc).lower()
    # A generic 429 can mean minute-level pressure. Do not call it daily
    # exhaustion without evidence; still stop all workflows for a cooldown.
    if is_daily_quota_error(exc):
        bucket["daily_exhausted"] = True
    elif any(word in text for word in ("429", "resource_exhausted", "503", "unavailable")):
        bucket["blocked_until"] = ((now or datetime.now(timezone.utc)) + timedelta(minutes=30)).isoformat()
    atomic_write_json(path, ledger)
