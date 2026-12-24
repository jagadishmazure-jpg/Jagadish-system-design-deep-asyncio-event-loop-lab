import asyncio
import pytest
from asyncio_event_loop.core import (fake_fetch, gather_in_input_order,
    completion_order, run_with_concurrency_cap, fetch_with_timeout,
    detect_blocking_calls, northharvest_specs)

def run(coro):
    return asyncio.run(coro)

def test_fake_fetch_returns_value():
    r = run(fake_fetch("inventory", 0))
    assert r["value"] == "inventory-result"

def test_gather_preserves_input_order():
    results = run(gather_in_input_order(northharvest_specs()))
    assert [r["name"] for r in results] == ["inventory", "pricing", "delivery-slot"]

def test_completion_order_differs_from_input():
    finished = run(completion_order(northharvest_specs()))
    assert finished == ["pricing", "delivery-slot", "inventory"]

def test_gather_empty():
    assert run(gather_in_input_order([])) == []

def test_gather_single():
    results = run(gather_in_input_order([("only", 0)]))
    assert [r["name"] for r in results] == ["only"]

def test_concurrency_cap_respected():
    specs = [(f"lookup-{i}", 0.02) for i in range(9)]
    results, peak = run(run_with_concurrency_cap(specs, cap=3))
    assert peak <= 3
    assert len(results) == 9

def test_concurrency_cap_one_is_serial_peak():
    specs = [(f"lookup-{i}", 0.01) for i in range(4)]
    _, peak = run(run_with_concurrency_cap(specs, cap=1))
    assert peak == 1

def test_capped_results_in_input_order():
    specs = [("a", 0.03), ("b", 0.01), ("c", 0.02)]
    results, _ = run(run_with_concurrency_cap(specs, cap=2))
    assert [r["name"] for r in results] == ["a", "b", "c"]

def test_timeout_returns_marker():
    r = run(fetch_with_timeout("slow", delay=0.2, timeout=0.01))
    assert r == {"name": "slow", "error": "timeout"}

def test_fast_fetch_beats_timeout():
    r = run(fetch_with_timeout("fast", delay=0, timeout=1))
    assert r["value"] == "fast-result"

def test_blocking_detector_flags_long_call():
    report = detect_blocking_calls([("parse", 2), ("sync-http", 250), ("log", 1)])
    assert report["flagged"] == [("sync-http", 250)]
    assert report["healthy"] is False

def test_blocking_detector_healthy():
    report = detect_blocking_calls([("parse", 2), ("log", 1)])
    assert report["healthy"] is True and report["flagged"] == []

def test_blocking_detector_worst_stall():
    report = detect_blocking_calls([("a", 30), ("b", 90), ("c", 10)])
    assert report["worst_stall_ms"] == 90

def test_blocking_detector_empty():
    report = detect_blocking_calls([])
    assert report["worst_stall_ms"] == 0 and report["healthy"] is True

def test_blocking_detector_custom_budget():
    report = detect_blocking_calls([("a", 30)], budget_ms=50)
    assert report["healthy"] is True

def test_blocking_detector_at_budget_not_flagged():
    report = detect_blocking_calls([("a", 10)], budget_ms=10)
    assert report["flagged"] == []

def test_many_tasks_all_complete():
    specs = [(f"t-{i}", 0) for i in range(50)]
    results = run(gather_in_input_order(specs))
    assert [r["name"] for r in results] == [f"t-{i}" for i in range(50)]

def test_exception_in_task_propagates_through_gather():
    async def boom():
        raise ValueError("lookup failed")
    async def main():
        await asyncio.gather(fake_fetch("ok", 0), boom())
    with pytest.raises(ValueError):
        run(main())

def test_specs_are_fictional_lookups():
    names = [n for n, _ in northharvest_specs()]
    assert names == ["inventory", "pricing", "delivery-slot"]

def test_cap_larger_than_tasks():
    specs = [("a", 0.01), ("b", 0.01)]
    results, peak = run(run_with_concurrency_cap(specs, cap=10))
    assert peak == 2 and len(results) == 2
