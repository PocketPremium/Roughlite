import os
import sys
from typing import Any, overload

from lib.event import Connection, Event
from lib.react import Source
from lib.vector import Vector2

os.system("")

type Color = tuple[int, int, int]

RESET_COLOR = "\033[0m"

DEFAULT_HEART_ASCII = (
    " ♥♥   ♥♥ \n"
    "♥♥♥♥ ♥♥♥♥\n"
    "♥♥♥♥♥♥♥♥♥\n"
    " ♥♥♥♥♥♥♥ \n"
    "  ♥♥♥♥♥  \n"
    "   ♥♥♥   \n"
    "    ♥    "
)


def rgb_fg(color: Color | None) -> str:
    if color is None:
        return ""
    return f"\033[38;2;{color[0]};{color[1]};{color[2]}m"


def rgb_bg(color: Color | None) -> str:
    if color is None:
        return ""
    return f"\033[48;2;{color[0]};{color[1]};{color[2]}m"


def get_terminal_size() -> Vector2:
    size = os.get_terminal_size()
    return Vector2(size.columns, max(1, size.lines - 1))


class Property[T]:
    """Типизированный дескриптор свойства с поддержкой Event и реактивного Source."""

    def __init__(self, default: T) -> None:
        self.default = default
        self.name = ""

    def __set_name__(self, owner: type[BaseObject], name: str) -> None:
        self.name = name

    @overload
    def __get__(self, instance: None, owner: type[BaseObject]) -> Property[T]: ...

    @overload
    def __get__(self, instance: BaseObject, owner: type[BaseObject]) -> T: ...

    def __get__(
        self, instance: BaseObject | None, owner: type[BaseObject]
    ) -> T | Property[T]:
        if instance is None:
            return self
        return instance._get_raw(self.name, self.default)

    def __set__(self, instance: BaseObject, value: T | Source[T]) -> None:
        instance._set_raw(self.name, value, self.default)


class BaseObject:
    def __init__(self) -> None:
        self._values: dict[str, Any] = {}
        self._signals: dict[str, Event[Any, Any]] = {}
        self._source_connections: dict[str, Connection] = {}

    def _get_raw(self, name: str, default: Any) -> Any:
        return self._values.get(name, default)

    def _set_raw(self, name: str, value: Any, default: Any) -> None:
        old_conn = self._source_connections.pop(name, None)
        if old_conn is not None:
            old_conn.disconnect()

        if isinstance(value, Source):
            self._source_connections[name] = value.observe(
                lambda _old, new_val: self._apply_value(name, new_val, default)
            )
            return

        self._apply_value(name, value, default)

    def _apply_value(self, name: str, new_value: Any, default: Any) -> None:
        old_value = self._values.get(name, default)
        if old_value != new_value:
            self._values[name] = new_value
            signal = self._signals.get(name)
            if signal is not None:
                signal.fire(old_value, new_value)

    def get_property_changed_signal(self, property_name: str) -> Event[Any, Any]:
        if not hasattr(type(self), property_name):
            raise AttributeError(
                f"'{type(self).__name__}' has no property '{property_name}'"
            )
        signal = self._signals.get(property_name)
        if signal is None:
            signal = Event[Any, Any]()
            self._signals[property_name] = signal
        return signal

    def cleanup_sources(self) -> None:
        for conn in self._source_connections.values():
            conn.disconnect()
        self._source_connections.clear()


class UDim:
    def __init__(self, scale: float = 0.0, offset: int = 0) -> None:
        self.scale = scale
        self.offset = offset

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, UDim):
            return NotImplemented
        return self.scale == other.scale and self.offset == other.offset


class UDim2:
    def __init__(
        self,
        x_scale: float = 0.0,
        x_offset: int = 0,
        y_scale: float = 0.0,
        y_offset: int = 0,
    ) -> None:
        self.x_scale = x_scale
        self.x_offset = x_offset
        self.y_scale = y_scale
        self.y_offset = y_offset

    def __add__(self, other: UDim2) -> UDim2:
        return UDim2(
            self.x_scale + other.x_scale,
            self.x_offset + other.x_offset,
            self.y_scale + other.y_scale,
            self.y_offset + other.y_offset,
        )

    def __sub__(self, other: UDim2) -> UDim2:
        return UDim2(
            self.x_scale - other.x_scale,
            self.x_offset - other.x_offset,
            self.y_scale - other.y_scale,
            self.y_offset - other.y_offset,
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, UDim2):
            return NotImplemented
        return (
            self.x_scale == other.x_scale
            and self.x_offset == other.x_offset
            and self.y_scale == other.y_scale
            and self.y_offset == other.y_offset
        )


class Rect:
    def __init__(self, x: float, y: float, width: float, height: float) -> None:
        self.x = round(x)
        self.y = round(y)
        self.width = max(0, round(width))
        self.height = max(0, round(height))

    def collidepoint(self, pos: tuple[int, int] | Vector2) -> bool:
        px = pos.x if isinstance(pos, Vector2) else pos[0]
        py = pos.y if isinstance(pos, Vector2) else pos[1]
        return self.x <= px < self.x + self.width and self.y <= py < self.y + self.height

    def colliderect(self, other: Rect) -> bool:
        return (
            self.x < other.x + other.width
            and self.x + self.width > other.x
            and self.y < other.y + other.height
            and self.y + self.height > other.y
        )


class Cell:
    __slots__ = ("char", "fg", "bg")

    def __init__(
        self,
        char: str = " ",
        fg: Color | None = None,
        bg: Color | None = None,
    ) -> None:
        self.char = char
        self.fg = fg
        self.bg = bg


class ScreenBuffer:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.grid: list[list[Cell]] = [
            [Cell() for _ in range(width)] for _ in range(height)
        ]

    def put(
        self,
        x: int,
        y: int,
        char: str,
        fg: Color | None = None,
        bg: Color | None = None,
    ) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            cell = self.grid[y][x]
            cell.char = char
            if fg is not None:
                cell.fg = fg
            if bg is not None:
                cell.bg = bg

    def render(self) -> None:
        lines: list[str] = ["\033[H"]
        for row in self.grid:
            line_parts: list[str] = []
            last_fg: Color | None = None
            last_bg: Color | None = None
            for cell in row:
                if cell.fg != last_fg or cell.bg != last_bg:
                    line_parts.append(RESET_COLOR)
                    if cell.fg is not None:
                        line_parts.append(rgb_fg(cell.fg))
                    if cell.bg is not None:
                        line_parts.append(rgb_bg(cell.bg))
                    last_fg = cell.fg
                    last_bg = cell.bg
                line_parts.append(cell.char)
            line_parts.append(RESET_COLOR)
            lines.append("".join(line_parts))

        sys.stdout.write("\n".join(lines))
        sys.stdout.flush()


gui_objects: list[GuiObject] = []
clicked: Event[Vector2] = Event[Vector2]()

_hovered_object: GuiObject | None = None
_held_object: GuiObject | None = None
_is_dirty: bool = True


def mark_dirty() -> None:
    global _is_dirty
    _is_dirty = True


class GuiObject(BaseObject):
    position: Property[UDim2] = Property(UDim2(0.0, 0, 0.0, 0))
    anchor_point: Property[Vector2] = Property(Vector2(0, 0))
    size: Property[UDim2] = Property(UDim2(0.0, 0, 0.0, 0))
    z_index: Property[int] = Property(0)
    color: Property[Color | None] = Property((30, 30, 30))
    background_transparency: Property[bool] = Property(False)
    border_size: Property[int] = Property(1)
    border_color: Property[Color | None] = Property((200, 200, 200))
    corner_radius: Property[int] = Property(0)
    visible: Property[bool] = Property(True)
    parent: Property[GuiObject | None] = Property(None)

    def __init__(self) -> None:
        super().__init__()
        self.mouse_enter: Event[()] = Event[()]()
        self.mouse_leave: Event[()] = Event[()]()
        self._drawing: Event[ScreenBuffer] = Event[ScreenBuffer]()

        self.get_property_changed_signal("z_index").connect(
            lambda *_: gui_objects.sort(key=lambda item: item.z_index)
        )

        gui_objects.append(self)
        gui_objects.sort(key=lambda item: item.z_index)
        mark_dirty()

    def _apply_value(self, name: str, new_value: Any, default: Any) -> None:
        super()._apply_value(name, new_value, default)
        mark_dirty()

    def destroy(self) -> None:
        self.cleanup_sources()
        if self in gui_objects:
            gui_objects.remove(self)
            mark_dirty()

    def get_absolute_size(self) -> Vector2:
        parent_size = (
            get_terminal_size()
            if self.parent is None
            else self.parent.get_absolute_size()
        )
        return parent_size * Vector2(self.size.x_scale, self.size.y_scale) + Vector2(
            self.size.x_offset, self.size.y_offset
        )

    def get_absolute_position(self) -> Vector2:
        if self.parent is None:
            parent_pos = Vector2(0, 0)
            parent_size = get_terminal_size()
        else:
            parent_pos = self.parent.get_absolute_position()
            parent_size = self.parent.get_absolute_size()

        return (
            parent_pos
            + parent_size * Vector2(self.position.x_scale, self.position.y_scale)
            + Vector2(self.position.x_offset, self.position.y_offset)
            - self.get_absolute_size() * self.anchor_point
        )

    def get_rect(self) -> Rect:
        pos = self.get_absolute_position()
        size = self.get_absolute_size()
        return Rect(pos.x, pos.y, size.x, size.y)

    def is_inside(self, other: GuiObject) -> bool:
        return self.get_rect().colliderect(other.get_rect())

    def is_visible(self) -> bool:
        if self.visible and self.parent is not None:
            return self.parent.is_visible()
        return self.visible

    def draw(self, buffer: ScreenBuffer) -> None:
        rect = self.get_rect()
        if rect.width <= 0 or rect.height <= 0:
            return

        bg = None if self.background_transparency else self.color

        if bg is not None:
            for dy in range(rect.height):
                for dx in range(rect.width):
                    buffer.put(rect.x + dx, rect.y + dy, " ", bg=bg)

        if self.border_size > 0 and rect.width >= 2 and rect.height >= 2:
            tl, tr, bl, br = (
                ("╭", "╮", "╰", "╯")
                if self.corner_radius > 0
                else ("┌", "┐", "└", "┘")
            )
            fg = self.border_color

            buffer.put(rect.x, rect.y, tl, fg=fg, bg=bg)
            buffer.put(rect.x + rect.width - 1, rect.y, tr, fg=fg, bg=bg)
            buffer.put(rect.x, rect.y + rect.height - 1, bl, fg=fg, bg=bg)
            buffer.put(
                rect.x + rect.width - 1, rect.y + rect.height - 1, br, fg=fg, bg=bg
            )

            for dx in range(1, rect.width - 1):
                buffer.put(rect.x + dx, rect.y, "─", fg=fg, bg=bg)
                buffer.put(rect.x + dx, rect.y + rect.height - 1, "─", fg=fg, bg=bg)

            for dy in range(1, rect.height - 1):
                buffer.put(rect.x, rect.y + dy, "│", fg=fg, bg=bg)
                buffer.put(rect.x + rect.width - 1, rect.y + dy, "│", fg=fg, bg=bg)

        self._drawing.fire(buffer)


class TextObject(GuiObject):
    text: Property[str] = Property("Button")
    text_color: Property[Color] = Property((255, 255, 255))

    def __init__(self) -> None:
        super().__init__()
        self._drawing.connect(self._on_drawing)

    def _on_drawing(self, buffer: ScreenBuffer) -> None:
        rect = self.get_rect()
        if rect.width <= 0 or rect.height <= 0:
            return

        lines = self.text.split("\n")
        start_y = rect.y + (rect.height - len(lines)) // 2
        padding = 2 if self.border_size > 0 else 0

        for i, line in enumerate(lines):
            y = start_y + i
            if not (rect.y <= y < rect.y + rect.height):
                continue
            visible_text = line[: max(0, rect.width - padding)]
            start_x = rect.x + (rect.width - len(visible_text)) // 2
            for j, ch in enumerate(visible_text):
                buffer.put(start_x + j, y, ch, fg=self.text_color)


class ImageObject(GuiObject):
    image: Property[str] = Property(DEFAULT_HEART_ASCII)
    image_color: Property[Color] = Property((255, 80, 80))

    def __init__(self) -> None:
        super().__init__()
        self._drawing.connect(self._on_draw)

    def _on_draw(self, buffer: ScreenBuffer) -> None:
        rect = self.get_rect()
        lines = self.image.splitlines()
        for dy, line in enumerate(lines):
            if dy >= rect.height:
                break
            for dx, ch in enumerate(line):
                if dx >= rect.width:
                    break
                if ch != " ":
                    buffer.put(rect.x + dx, rect.y + dy, ch, fg=self.image_color)


class ClickableObject(GuiObject):
    def __init__(self) -> None:
        super().__init__()
        self.clicked: Event[()] = Event()
        self.left_button_down: Event[()] = Event()


class Frame(GuiObject):
    pass


class TextLabel(TextObject):
    pass


class TextButton(TextObject, ClickableObject):
    pass


class ImageLabel(ImageObject):
    pass


class ImageButton(ImageObject, ClickableObject):
    pass


def update_gui(
    mouse_pos: Vector2 | None = None,
    mouse_down: bool = False,
    mouse_up: bool = False,
) -> None:
    global _hovered_object, _held_object, _is_dirty

    if mouse_pos is not None:
        current_hover: GuiObject | None = None
        for i in range(len(gui_objects) - 1, -1, -1):
            gui_obj = gui_objects[i]
            if not gui_obj.is_visible():
                continue
            if gui_obj.get_rect().collidepoint(mouse_pos):
                current_hover = gui_obj
                break

        if _hovered_object != current_hover:
            if _hovered_object is not None:
                _hovered_object.mouse_leave.fire()
            if current_hover is not None:
                current_hover.mouse_enter.fire()
            _hovered_object = current_hover

        did_click = True
        if (
            mouse_down
            and isinstance(_hovered_object, ClickableObject)
            and _held_object != _hovered_object
        ):
            _held_object = _hovered_object
            _held_object.left_button_down.fire()

        if mouse_up:
            if (
                isinstance(_hovered_object, ClickableObject)
                and _held_object == _hovered_object
            ):
                _hovered_object.clicked.fire()
                did_click = False
            _held_object = None

        if did_click and mouse_up:
            clicked.fire(mouse_pos)

    if not _is_dirty:
        return

    _is_dirty = False
    size = get_terminal_size()
    buffer = ScreenBuffer(int(size.x), int(size.y))

    for gui_obj in gui_objects:
        if gui_obj.is_visible():
            gui_obj.draw(buffer)

    buffer.render()