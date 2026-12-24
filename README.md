# Jagadish-system-design-deep-asyncio-event-loop-lab

By Aventure Cloud

## Asyncio and the Event Loop

Async tasks for fictional NorthHarvest lookups, gather result ordering versus completion ordering, a semaphore that caps concurrency, timeouts, and a blocking-call detection model that flags calls which would stall the loop.

All data is fictional (NorthHarvest) and offline. Standard library only;
no keys, no live services.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

The demo prints the real behaviour of the code. The evaluation gate checks
that behaviour and prints PASS only when every check holds.

## Layout

- `asyncio_event_loop/core.py` — the implementation
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate

## Honest limits

Sleeps are tiny stand-ins for I/O waits; no network is touched. Ordering assertions use clearly separated delays and exact result lists, not wall-clock timing. The blocking detector is a model over supplied call durations, plus one real check that a blocking sleep delays a heartbeat task.
