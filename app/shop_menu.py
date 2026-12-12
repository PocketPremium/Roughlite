from collections.abc import Callable

from app.player import player
from lib.ui import Frame, TextButton, TextLabel, UDim2
from lib.vector import Vector2

class ShopMenu:
    def __init__(self, on_back: Callable[[], None]) -> None:
        self._on_back = on_back

        self.root = Frame()
        self.root.size = UDim2(0.0, 64, 0.0, 22)
        self.root.position = UDim2(0.5, 0, 0.5, 0)
        self.root.anchor_point = Vector2(0.5, 0.5)
        self.root.color = (26, 24, 20)
        self.root.border_color = (210, 175, 80)
        self.root.corner_radius = 1

        self.title = TextLabel()
        self.title.parent = self.root
        self.title.size = UDim2(1.0, -4, 0.0, 2)
        self.title.position = UDim2(0.5, 0, 0.0, 1)
        self.title.anchor_point = Vector2(0.5, 0.0)
        self.title.text = "=== OLD MERCHANT'S SHOP ==="
        self.title.text_color = (255, 215, 80)
        self.title.border_size = 0
        self.title.background_transparency = True

        self.stats_label = TextLabel()
        self.stats_label.parent = self.root
        self.stats_label.size = UDim2(1.0, -4, 0.0, 1)
        self.stats_label.position = UDim2(0.5, 0, 0.0, 3)
        self.stats_label.anchor_point = Vector2(0.5, 0.0)
        self.stats_label.text_color = (140, 225, 165)
        self.stats_label.border_size = 0
        self.stats_label.background_transparency = True

        self.info_label = TextLabel()
        self.info_label.parent = self.root
        self.info_label.size = UDim2(1.0, -4, 0.0, 1)
        self.info_label.position = UDim2(0.5, 0, 0.0, 4)
        self.info_label.anchor_point = Vector2(0.5, 0.0)
        self.info_label.text = '"Got shiny coins? Pick your gear!"'
        self.info_label.text_color = (200, 195, 180)
        self.info_label.border_size = 0
        self.info_label.background_transparency = True

        self.lantern_btn = self._create_item_btn(
            y_offset=6,
            on_click=self._buy_lantern,
        )
        self.armor_btn = self._create_item_btn(
            y_offset=10,
            on_click=self._buy_armor,
        )
        self.hp_btn = self._create_item_btn(
            y_offset=14,
            on_click=self._buy_hp,
        )

        self.back_btn = TextButton()
        self.back_btn.parent = self.root
        self.back_btn.size = UDim2(0.45, 0, 0.0, 3)
        self.back_btn.position = UDim2(0.5, 0, 0.0, 18)
        self.back_btn.anchor_point = Vector2(0.5, 0.0)
        self.back_btn.text = "Back to Camp"
        self.back_btn.color = (55, 45, 55)
        self.back_btn.border_color = (150, 155, 180)
        self.back_btn.corner_radius = 1

        def on_back_enter() -> None:
            self.back_btn.color = (90, 70, 90)
            self.back_btn.border_color = (255, 255, 255)

        def on_back_leave() -> None:
            self.back_btn.color = (55, 45, 55)
            self.back_btn.border_color = (150, 155, 180)

        self.back_btn.mouse_enter.connect(on_back_enter)
        self.back_btn.mouse_leave.connect(on_back_leave)
        self.back_btn.clicked.connect(self._handle_back)

        self._refresh_shop()

    def _create_item_btn(
        self,
        y_offset: int,
        on_click: Callable[[], None],
    ) -> TextButton:
        btn = TextButton()
        btn.parent = self.root
        btn.size = UDim2(0.88, 0, 0.0, 3)
        btn.position = UDim2(0.5, 0, 0.0, y_offset)
        btn.anchor_point = Vector2(0.5, 0.0)
        btn.color = (45, 48, 38)
        btn.border_color = (155, 150, 120)
        btn.corner_radius = 1

        def on_enter() -> None:
            btn.color = (75, 80, 60)
            btn.border_color = (255, 255, 255)

        def on_leave() -> None:
            btn.color = (45, 48, 38)
            btn.border_color = (155, 150, 120)

        btn.mouse_enter.connect(on_enter)
        btn.mouse_leave.connect(on_leave)
        btn.clicked.connect(on_click)
        return btn

    def _get_armor_reduction(self, armor: int) -> int:
        return round((armor / (10 + armor)) * 100)

    def _get_armor_cost(self) -> int:
        return 15 + (player.armor.get() // 2) * 12

    def _get_hp_cost(self) -> int:
        bonus_hp = max(0, player.hp.get() - 100)
        return 20 + (bonus_hp // 25) * 15

    def _buy_lantern(self) -> None:
        cost = 25
        if player.has_lantern.get():
            self._set_message("You already own the lantern!", (200, 180, 100))
            return
        if player.coins.get() < cost:
            self._set_message("Not enough coins for the lantern!", (240, 90, 90))
            return

        player.coins.set(player.coins.get() - cost)
        player.has_lantern.set(True)
        self._set_message("Bought Lantern! Cave paths are now revealed.", (120, 240, 140))
        self._refresh_shop()

    def _buy_armor(self) -> None:
        cost = self._get_armor_cost()
        if player.coins.get() < cost:
            self._set_message("Not enough coins to reinforce armor!", (240, 90, 90))
            return

        player.coins.set(player.coins.get() - cost)
        player.armor.set(player.armor.get() + 2)
        reduction = self._get_armor_reduction(player.armor.get())
        self._set_message(
            f"Armor upgraded to {player.armor.get()} ({reduction}% reduction)!",
            (120, 240, 140),
        )
        self._refresh_shop()

    def _buy_hp(self) -> None:
        cost = self._get_hp_cost()
        if player.coins.get() < cost:
            self._set_message("Not enough coins for a Vitality Heart!", (240, 90, 90))
            return

        player.coins.set(player.coins.get() - cost)
        player.hp.set(player.hp.get() + 25)
        self._set_message(f"Max HP increased to {player.hp.get()}!", (120, 240, 140))
        self._refresh_shop()

    def _set_message(self, text: str, color: tuple[int, int, int]) -> None:
        self.info_label.text = text
        self.info_label.text_color = color

    def _refresh_shop(self) -> None:
        lantern_status = "Yes" if player.has_lantern.get() else "No"
        current_armor = player.armor.get()
        current_red = self._get_armor_reduction(current_armor)
        next_red = self._get_armor_reduction(current_armor + 2)

        self.stats_label.text = (
            f"Coins: {player.coins.get()} | "
            f"HP: {player.hp.get()} | "
            f"Armor: {current_armor} ({current_red}%) | "
            f"Lantern: {lantern_status}"
        )

        if player.has_lantern.get():
            self.lantern_btn.text = "Traveler's Lantern — [OWNED]"
        else:
            self.lantern_btn.text = "Traveler's Lantern (Cave Scout) — 25 Coins"

        self.armor_btn.text = (
            f"Reinforce Armor (+2 | {current_red}% -> {next_red}%) — "
            f"{self._get_armor_cost()} Coins"
        )
        self.hp_btn.text = (
            f"Vitality Heart (+25 Max HP) — {self._get_hp_cost()} Coins"
        )

    def _handle_back(self) -> None:
        self.destroy()
        self._on_back()

    def destroy(self) -> None:
        self.lantern_btn.destroy()
        self.armor_btn.destroy()
        self.hp_btn.destroy()
        self.back_btn.destroy()
        self.info_label.destroy()
        self.stats_label.destroy()
        self.title.destroy()
        self.root.destroy()