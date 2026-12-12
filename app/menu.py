from collections.abc import Callable

from lib.ui import Frame, TextButton, TextLabel, UDim2
from lib.vector import Vector2

TITLE_ART = (
    "█▀▀█ █▀▀█ █  █ █▀▀▀ █  █ █    ▀█▀ ▀▀█▀▀ █▀▀▀\n"
    "█▄▄▀ █  █ █  █ █ ▀█ █▀▀█ █     █    █   █▀▀ \n"
    "▀  ▀ ▀▀▀▀  ▀▀▀ ▀▀▀▀ ▀  ▀ ▀▀▀▀ ▀▀▀   ▀   ▀▀▀▀"
)


class MainMenu:
    def __init__(
        self,
        on_play: Callable[[], None],
        on_exit: Callable[[], None],
    ) -> None:
        self._on_play = on_play
        self._on_exit = on_exit

        # 1. Контейнер меню строго по центру экрана
        self.root = Frame()
        self.root.size = UDim2(0.0, 56, 0.0, 17)
        self.root.position = UDim2(0.5, 0, 0.5, 0)
        self.root.anchor_point = Vector2(0.5, 0.5)
        self.root.color = (22, 22, 30)
        self.root.border_color = (110, 120, 160)
        self.root.corner_radius = 1

        # 2. Заголовок ROUGHLITE сверху внутри рамки
        self.title = TextLabel()
        self.title.parent = self.root
        self.title.size = UDim2(1.0, -4, 0.0, 5)
        self.title.position = UDim2(0.5, 0, 0.0, 2)
        self.title.anchor_point = Vector2(0.5, 0.0)
        self.title.text = TITLE_ART
        self.title.text_color = (235, 190, 75)
        self.title.border_size = 0
        self.title.background_transparency = True

        # 3. Кнопка «Играть»
        self.play_btn = self._create_button(
            text="Play",
            y_offset=9,
            base_color=(40, 75, 55),
            hover_color=(65, 125, 90),
            on_click=self._handle_play,
        )

        # 4. Кнопка «Выход»
        self.exit_btn = self._create_button(
            text="Exit",
            y_offset=13,
            base_color=(80, 40, 45),
            hover_color=(135, 65, 75),
            on_click=self._handle_exit,
        )

    def _create_button(
        self,
        text: str,
        y_offset: int,
        base_color: tuple[int, int, int],
        hover_color: tuple[int, int, int],
        on_click: Callable[[], None],
    ) -> TextButton:
        btn = TextButton()
        btn.parent = self.root
        btn.size = UDim2(0.6, 0, 0.0, 3)
        btn.position = UDim2(0.5, 0, 0.0, y_offset)
        btn.anchor_point = Vector2(0.5, 0.0)
        btn.text = text
        btn.color = base_color
        btn.border_color = (160, 165, 190)
        btn.corner_radius = 1

        def on_enter() -> None:
            btn.color = hover_color
            btn.border_color = (255, 255, 255)

        def on_leave() -> None:
            btn.color = base_color
            btn.border_color = (160, 165, 190)

        btn.mouse_enter.connect(on_enter)
        btn.mouse_leave.connect(on_leave)
        btn.clicked.connect(on_click)
        return btn

    def _handle_play(self) -> None:
        self.set_visible(False)
        self._on_play()

    def _handle_exit(self) -> None:
        self._on_exit()

    def set_visible(self, visible: bool) -> None:
        self.root.visible = visible

    def destroy(self) -> None:
        self.play_btn.destroy()
        self.exit_btn.destroy()
        self.title.destroy()
        self.root.destroy()