# ui/log_bus.py
"""
Lightweight in-memory log bus shared across all pages.

Pages call LogBus.log(message, kind) whenever a runtime action happens
(login, snapshot generation, excel generation, connection tests, errors,
settings changes, etc). The Logs page subscribes to the bus so that it
always displays the full running history, even though it is rebuilt
every time the user navigates to it.
"""

import datetime

VALID_KINDS = {"info", "success", "warning", "error"}


class LogBus:
    _listeners = []
    _history = []  # list of (timestamp_str, kind, message)

    @classmethod
    def log(cls, message, kind="info"):
        if kind not in VALID_KINDS:
            kind = "info"

        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        entry = (timestamp, kind, message)
        cls._history.append(entry)

        for listener in list(cls._listeners):
            try:
                listener(entry)
            except Exception:
                # Never let a broken UI listener break app logic.
                pass

        return entry

    @classmethod
    def subscribe(cls, listener):
        if listener not in cls._listeners:
            cls._listeners.append(listener)

    @classmethod
    def unsubscribe(cls, listener):
        if listener in cls._listeners:
            cls._listeners.remove(listener)

    @classmethod
    def history(cls):
        return list(cls._history)

    @classmethod
    def clear_history(cls):
        cls._history = []
