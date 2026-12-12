from collections.abc import Callable

from lib.ui import Frame, TextButton, TextLabel, UDim2
from lib.vector import Vector2


class HubMenu:
    def __init__(
        self,
        on_dungeon: Callable[[], None],
        on_shop: Callable[[], None],
        on_back: Callable[[], None],
    ) -> None:
        self._on_dungeon = on_dungeon
        self._on_shop = on_shop
        self._on_back = on_back

        self.root = Frame()
        self.root.size = UDim2(0.0, 50, 0.0, 17)
        self.root.position = UDim2(0.5, 0, 0.5, 0)
        self.root.anchor_point = Vector2(0.5, 0.5)
        self.root.color = (22, 24, 32)
        self.root.border_color = (110, 125, 165)
        self.root.corner_radius = 1

        self.title = TextLabel()
        self.title.parent = self.root
        self.title.size = UDim2(1.0, -4, 0.0, 2)
        self.title.position = UDim2(0.5, 0, 0.0, 1)
        self.title.anchor_point = Vector2(0.5, 0.0)
        self.title.text = "=== WANDERER'S BASE ==="
        self.title.text_color = (235, 195, 80)
        self.title.border_size = 0
        self.title.background_transparency = True

        self.info_label = TextLabel()
        self.info_label.parent = self.root
        self.info_label.size = UDim2(1.0, -4, 0.0, 1)
        self.info_label.position = UDim2(0.5, 0, 0.0, 3)
        self.info_label.anchor_point = Vector2(0.5, 0.0)
        self.info_label.text = "Choose your next move:"
        self.info_label.text_color = (170, 180, 200)
        self.info_label.border_size = 0
        self.info_label.background_transparency = True

        self.dungeon_btn = self._create_button(
            text="To Dungeon",
            y_offset=5,
            base_color=(40, 75, 55),
            hover_color=(65, 125, 90),
            on_click=self._handle_dungeon,
        )

        self.shop_btn = self._create_button(
            text="To Shop",
            y_offset=9,
            base_color=(65, 60, 40),
            hover_color=(110, 100, 60),
            on_click=self._handle_shop,
        )

        self.back_btn = self._create_button(
            text="BACK",
            y_offset=13,
            base_color=(55, 45, 55),
            hover_color=(90, 70, 90),
            on_click=self._handle_back,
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
        btn.size = UDim2(0.65, 0, 0.0, 3)
        btn.position = UDim2(0.5, 0, 0.0, y_offset)
        btn.anchor_point = Vector2(0.5, 0.0)
        btn.text = text
        btn.color = base_color
        btn.border_color = (150, 155, 180)
        btn.corner_radius = 1

        def on_enter() -> None:
            btn.color = hover_color
            btn.border_color = (255, 255, 255)

        def on_leave() -> None:
            btn.color = base_color
            btn.border_color = (150, 155, 180)

        btn.mouse_enter.connect(on_enter)
        btn.mouse_leave.connect(on_leave)
        btn.clicked.connect(on_click)
        return btn

    def _handle_dungeon(self) -> None:
        self.destroy()
        self._on_dungeon()

    def _handle_shop(self) -> None:
        self.destroy()
        self._on_shop()

    def _handle_back(self) -> None:
        self.destroy()
        self._on_back()

    def destroy(self) -> None:
        self.dungeon_btn.destroy()
        self.shop_btn.destroy()
        self.back_btn.destroy()
        self.info_label.destroy()
        self.title.destroy()
        self.root.destroy()