import ctypes
import sys
from ctypes import wintypes
from enum import IntEnum

from lib.event import Event
from lib.vector import Vector2

STD_INPUT_HANDLE = -10
ENABLE_MOUSE_INPUT = 0x0010
ENABLE_EXTENDED_FLAGS = 0x0080
ENABLE_QUICK_EDIT_MODE = 0x0040

KEY_EVENT = 0x0001
MOUSE_EVENT = 0x0002


class KeyCode(IntEnum):
    BACKSPACE = 8
    TAB = 9
    ENTER = 13
    SHIFT = 16
    CTRL = 17
    ALT = 18
    ESCAPE = 27
    SPACE = 32
    LEFT = 37
    UP = 38
    RIGHT = 39
    DOWN = 40
    A = 65
    D = 68
    E = 69
    S = 83
    W = 87


class _COORD(ctypes.Structure):
    _fields_ = [("X", wintypes.SHORT), ("Y", wintypes.SHORT)]


class _KEY_EVENT_RECORD(ctypes.Structure):
    _fields_ = [
        ("bKeyDown", wintypes.BOOL),
        ("wRepeatCount", wintypes.WORD),
        ("wVirtualKeyCode", wintypes.WORD),
        ("wVirtualScanCode", wintypes.WORD),
        ("uChar", wintypes.WCHAR),
        ("dwControlKeyState", wintypes.DWORD),
    ]


class _MOUSE_EVENT_RECORD(ctypes.Structure):
    _fields_ = [
        ("dwMousePosition", _COORD),
        ("dwButtonState", wintypes.DWORD),
        ("dwControlKeyState", wintypes.DWORD),
        ("dwEventFlags", wintypes.DWORD),
    ]


class _EventUnion(ctypes.Union):
    _fields_ = [
        ("KeyEvent", _KEY_EVENT_RECORD),
        ("MouseEvent", _MOUSE_EVENT_RECORD),
    ]


class _INPUT_RECORD(ctypes.Structure):
    _fields_ = [
        ("EventType", wintypes.WORD),
        ("Event", _EventUnion),
    ]


class InputService:
    def __init__(self) -> None:
        # События клавиатуры: передают (vk_code, char)
        self.key_down: Event[int, str] = Event[int, str]()
        self.key_up: Event[int, str] = Event[int, str]()

        # События мыши (аналог UserInputService в Roblox)
        self.mouse_moved: Event[Vector2] = Event[Vector2]()
        self.mouse_button_1_down: Event[Vector2] = Event[Vector2]()
        self.mouse_button_1_up: Event[Vector2] = Event[Vector2]()

        self._pressed_keys: set[int] = set()
        self._mouse_pos: Vector2 = Vector2(0, 0)
        self._left_pressed: bool = False
        self._old_mode: int | None = None

    def start(self) -> None:
        """Включает перехват мыши и переключает консоль в чистый режим."""
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(STD_INPUT_HANDLE)
        old_mode = wintypes.DWORD()
        kernel32.GetConsoleMode(handle, ctypes.byref(old_mode))
        self._old_mode = old_mode.value

        new_mode = (
            (old_mode.value & ~ENABLE_QUICK_EDIT_MODE)
            | ENABLE_EXTENDED_FLAGS
            | ENABLE_MOUSE_INPUT
        )
        kernel32.SetConsoleMode(handle, new_mode)

        sys.stdout.write("\033[?1049h\033[?25l")
        sys.stdout.flush()

    def stop(self) -> None:
        """Восстанавливает консоль при выходе из игры."""
        sys.stdout.write("\033[?25h\033[?1049l")
        sys.stdout.flush()

        if self._old_mode is not None:
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(STD_INPUT_HANDLE)
            kernel32.SetConsoleMode(handle, self._old_mode)

    def is_key_down(self, key_code: int) -> bool:
        """Проверяет, удерживается ли клавиша прямо сейчас."""
        return key_code in self._pressed_keys

    def get_mouse_location(self) -> Vector2:
        """Возвращает текущие координаты курсора в клетках терминала."""
        return self._mouse_pos

    def poll(self) -> None:
        """Читает все накопившиеся события клавиатуры и мыши за кадр."""
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(STD_INPUT_HANDLE)

        num_events = wintypes.DWORD()
        kernel32.GetNumberOfConsoleInputEvents(handle, ctypes.byref(num_events))
        if num_events.value == 0:
            return

        records = (_INPUT_RECORD * num_events.value)()
        read_count = wintypes.DWORD()
        kernel32.ReadConsoleInputW(
            handle, records, num_events.value, ctypes.byref(read_count)
        )

        for i in range(read_count.value):
            rec = records[i]
            if rec.EventType == KEY_EVENT:
                k = rec.Event.KeyEvent
                vk = int(k.wVirtualKeyCode)
                if k.bKeyDown:
                    if vk not in self._pressed_keys:
                        self._pressed_keys.add(vk)
                        self.key_down.fire(vk, k.uChar)
                else:
                    if vk in self._pressed_keys:
                        self._pressed_keys.remove(vk)
                        self.key_up.fire(vk, k.uChar)

            elif rec.EventType == MOUSE_EVENT:
                m = rec.Event.MouseEvent
                new_pos = Vector2(m.dwMousePosition.X, m.dwMousePosition.Y)
                if new_pos != self._mouse_pos:
                    self._mouse_pos = new_pos
                    self.mouse_moved.fire(new_pos)

                left_now = bool(m.dwButtonState & 0x0001)
                if left_now and not self._left_pressed:
                    self._left_pressed = True
                    self.mouse_button_1_down.fire(self._mouse_pos)
                elif not left_now and self._left_pressed:
                    self._left_pressed = False
                    self.mouse_button_1_up.fire(self._mouse_pos)


input_service = InputService()