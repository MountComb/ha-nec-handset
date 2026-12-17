"""Group numeric presses separately for each receiver."""

from collections.abc import Callable

MAX_DIGITS = 3
IDLE_SECONDS = 1.2


class Keypad:
    def __init__(self, schedule, publish):
        self._schedule = schedule
        self._publish = publish
        self._digits = ""
        self._cancel: Callable[[], None] | None = None

    def clear(self):
        if self._cancel is not None:
            self._cancel()
            self._cancel = None
        self._digits = ""

    def _submit(self):
        digits = self._digits
        self.clear()
        if digits:
            self._publish("number", {"digits": digits})

    def press(self, key: str):
        if key.isdigit():
            if self._cancel is not None:
                self._cancel()
                self._cancel = None
            self._digits += key
            if len(self._digits) >= MAX_DIGITS:
                self._submit()
            else:
                self._cancel = self._schedule(IDLE_SECONDS, self._submit).cancel
        elif key == "ok" and self._digits:
            self._submit()
        else:
            self.clear()
            self._publish(key, None)
