import asyncio
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / "custom_components/nec_handset"))
from keypad import Keypad, IDLE_SECONDS


async def main():
    events = []
    loop = asyncio.get_running_loop()
    pad = Keypad(loop.call_later, lambda *event: events.append(event))
    pad.press("1")
    pad.press("2")
    assert not events
    pad.press("3")
    assert events == [("number", {"digits": "123"})]
    pad.press("0")
    pad.press("0")
    pad.press("ok")
    pad.press("ok")
    pad.press("5")
    pad.press("up")
    pad.press("9")
    pad.clear()
    pad.press("4")
    await asyncio.sleep(IDLE_SECONDS * 0.6)
    pad.press("4")
    await asyncio.sleep(IDLE_SECONDS * 0.6)
    assert events[1:] == [("number", {"digits": "00"}), ("ok", None), ("up", None)]
    await asyncio.sleep(IDLE_SECONDS * 0.6)
    assert len(events) == 5 and events[-1] == ("number", {"digits": "44"})
    print("Keypad checks passed")


asyncio.run(main())
