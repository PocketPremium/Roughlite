from collections.abc import Callable

class Connection:
    def __init__(self, disconnect_fn: Callable[[], None]):
        self._disconnect_fn = disconnect_fn
        self.is_connected = True

    def disconnect(self) -> None:
        if self.is_connected:
            self.is_connected = False
            self._disconnect_fn()

class Event[*T]:
    def __init__(self) -> None:
        self._connections: dict[Callable[[*T], None], bool] = {}

    def connect(self, callback: Callable[[*T], None]) -> Connection:
        self._connections[callback] = False
        return Connection(lambda: self._disconnect(callback))

    def once(self, callback: Callable[[*T], None]) -> Connection:
        self._connections[callback] = True
        return Connection(lambda: self._disconnect(callback))

    def _disconnect(self, callback: Callable[[*T], None]) -> None:
        self._connections.pop(callback, None)

    def fire(self, *args: *T) -> None:
        for callback, is_once in list(self._connections.items()):
            if is_once:
                del self._connections[callback]
            callback(*args)