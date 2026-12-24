"""Asyncio tasks, gather ordering, concurrency caps, blocking detection.

Fictional NorthHarvest lookups, offline. asyncio.sleep stands in for I/O.
"""
import asyncio
import time


async def fake_fetch(name, delay):
    """Stand-in for an I/O lookup: waits without blocking the loop."""
    await asyncio.sleep(delay)
    return {"name": name, "delay": delay, "value": f"{name}-result"}


async def gather_in_input_order(specs):
    """asyncio.gather returns results in input order, not completion order."""
    return await asyncio.gather(*(fake_fetch(n, d) for n, d in specs))


async def completion_order(specs):
    """Record the order tasks actually finish in."""
    finished = []

    async def tracked(name, delay):
        result = await fake_fetch(name, delay)
        finished.append(name)
        return result

    await asyncio.gather(*(tracked(n, d) for n, d in specs))
    return finished


async def run_with_concurrency_cap(specs, cap):
    """Run fetches with at most `cap` in flight; report the peak seen."""
    semaphore = asyncio.Semaphore(cap)
    in_flight = 0
    peak = 0

    async def guarded(name, delay):
        nonlocal in_flight, peak
        async with semaphore:
            in_flight += 1
            peak = max(peak, in_flight)
            try:
                return await fake_fetch(name, delay)
            finally:
                in_flight -= 1

    results = await asyncio.gather(*(guarded(n, d) for n, d in specs))
    return results, peak


async def fetch_with_timeout(name, delay, timeout):
    """Return the result, or a timeout marker instead of raising."""
    try:
        return await asyncio.wait_for(fake_fetch(name, delay), timeout)
    except asyncio.TimeoutError:
        return {"name": name, "error": "timeout"}


def detect_blocking_calls(calls, budget_ms=10):
    """Model: flag synchronous calls longer than the loop budget.

    `calls` is a list of (name, duration_ms). A blocking call stalls every
    other task for its full duration, so the worst stall is the max.
    """
    flagged = [(n, d) for n, d in calls if d > budget_ms]
    worst = max((d for _, d in calls), default=0)
    return {"flagged": flagged, "worst_stall_ms": worst,
            "healthy": not flagged}


async def heartbeat_ticks(duration, interval=0.01):
    """Count heartbeat ticks while other work runs; blocking work starves it."""
    ticks = 0
    end = time.monotonic() + duration
    while time.monotonic() < end:
        ticks += 1
        await asyncio.sleep(interval)
    return ticks


def northharvest_specs():
    # Delays are clearly separated so completion order is deterministic.
    return [("inventory", 0.05), ("pricing", 0.01), ("delivery-slot", 0.03)]
