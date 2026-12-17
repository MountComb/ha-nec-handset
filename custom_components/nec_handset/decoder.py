"""Decode complete frames. Ignore standalone short repeat codes."""

from infrared_protocols.commands.nec import NECCommand

# ESPHome displays the inverted command byte above the command byte.
KEYS = {
    0x45: "a", 0x46: "b", 0x47: "c", 0x44: "d", 0x43: "e", 0x0D: "f",
    0x40: "up", 0x19: "down", 0x07: "left", 0x09: "right", 0x15: "ok",
    0x16: "0", 0x0C: "1", 0x18: "2", 0x5E: "3", 0x08: "4",
    0x1C: "5", 0x5A: "6", 0x42: "7", 0x52: "8", 0x4A: "9",
}


def decode(timings: list[int]) -> str | None:
    frame = NECCommand.from_raw_timings(timings)
    if frame is None or frame.address != 0xFF00:
        return None
    return KEYS.get(frame.command)
