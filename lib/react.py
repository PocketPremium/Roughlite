from collections.abc import Callable
from typing import Any
from lib.event import Connection, Event

current_dependencies: set[Source] | None = None

from collections.abc import Callable
from typing import Any

current_dependencies: set[Source[Any]] | None = None

class Effect:
    def __init__(self, callback: Callable[[], None]):
        self._callback = callback
        self._connections: list[Connection] = []
        self._is_running = False
        
        self._run()

    def _run(self) -> None:
        if self._is_running:
            return
        self._is_running = True

        for conn in self._connections:
            conn.disconnect()
        self._connections.clear()

        global current_dependencies
        previous_dependencies = current_dependencies
        current_dependencies = set()
        try:
            self._callback()
        finally:
            self._connections = [
                source.changed.connect(lambda _old, _new: self._run())
                for source in current_dependencies
            ]
            current_dependencies = previous_dependencies
            self._is_running = False

class Source[T = Any]:
    def __init__(self, value: T):
        self._value = value
        self.changed = Event[T, T]()

    def get(self) -> T:
        if current_dependencies is not None:
            current_dependencies.add(self)
        return self._value

    def set(self, value: T) -> None:
        if self._value == value:
            return
        old_value = self._value
        self._value = value
        self.changed.fire(old_value, value)
        
    def observe(self, callback: Callable[[T, T], None]) -> Connection:
        connection = self.changed.connect(callback)
        callback(self._value, self._value)
        return connection
