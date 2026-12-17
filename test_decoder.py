from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / "custom_components/nec_handset"))
from decoder import decode


def raw(command, address=0xFF00):
    bits = address | (command << 16)
    pulses = [9000, -4500]
    for i in range(32):
        pulses.extend([560, -1690 if bits & (1 << i) else -560])
    return pulses + [560, -10000]


codes = "BA45 B946 B847 BB44 BC43 F20D BF40 E619 F807 F609 EA15 E916 F30C E718 A15E F708 E31C A55A BD42 AD52 B54A"
keys = "a b c d e f up down left right ok 0 1 2 3 4 5 6 7 8 9"
for code, key in zip(codes.split(), keys.split(), strict=True):
    assert decode(raw(int(code, 16))) == key
for bad in (raw(0xBA45, 1), raw(0xBB45), raw(0xFF00), [9000, -2250, 560], []):
    assert decode(bad) is None
print("21 keys and 5 negative cases passed")
