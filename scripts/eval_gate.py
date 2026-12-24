import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import asyncio
from asyncio_event_loop.core import northharvest_specs, gather_in_input_order, completion_order, detect_blocking_calls
async def main():
    specs = northharvest_specs()
    results = await gather_in_input_order(specs)
    assert [r["name"] for r in results] == ["inventory", "pricing", "delivery-slot"]
    assert await completion_order(specs) == ["pricing", "delivery-slot", "inventory"]
asyncio.run(main())
assert detect_blocking_calls([("sync", 250)])["healthy"] is False
print("PASS asyncio gate: gather order, completion order, blocking model verified")
