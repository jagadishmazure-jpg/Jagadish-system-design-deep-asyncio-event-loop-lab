import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import asyncio
from asyncio_event_loop.core import northharvest_specs, gather_in_input_order, completion_order, run_with_concurrency_cap, fetch_with_timeout, detect_blocking_calls
async def main():
    specs = northharvest_specs()
    results = await gather_in_input_order(specs)
    print("gather result order (input order):", [r["name"] for r in results])
    print("actual completion order:          ", await completion_order(specs))
    _, peak = await run_with_concurrency_cap([(f"lookup-{i}", 0.02) for i in range(9)], cap=3)
    print(f"concurrency cap=3, peak in flight={peak}")
    print("timeout demo:", await fetch_with_timeout("slow-lookup", delay=0.2, timeout=0.01))
    report = detect_blocking_calls([("parse", 2), ("sync-http-call", 250), ("log", 1)])
    print(f"blocking-call model: flagged={report['flagged']} worst_stall_ms={report['worst_stall_ms']} healthy={report['healthy']}")
asyncio.run(main())
print("Note: asyncio.sleep stands in for I/O; no network is touched.")
