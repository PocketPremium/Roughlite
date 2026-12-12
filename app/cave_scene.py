from collections.abc import Callable

from app.dungeon import DungeonNode, NodeEvent, create_cave_entrance
from app.player import player
from lib.ui import Frame, ImageLabel, TextButton, TextLabel, UDim2
from lib.vector import Vector2

CAVE_FORK_ART = (
    "                                                           \n"
    "   .      *      .       *      .      *      .      *     \n"
    "     .        .       .       .       .       .       .    \n"
    "   *     .       *       .       *       .       *         \n"
    "                                                           \n"
    "                                                           \n"
    "         *       .       *       .       *       .         \n"
    "     .       .       .       .       .       .       .     \n"
    "   .      *      .       *      .      *      .      *     \n"
    "                                                           \n"
)

LEFT_ENTRANCE_ART = (
    "      .-------.  \n"
    "     /         \\ \n"
    "    |           | \n"
    "    |          / \n"
    "   /          /  \n"
    "  /          /   \n"
    " /          /    \n"
    "/          /      \n"
)

CENTER_ENTRANCE_ART = (
    "  .---------.   \n"
    " /           \\ \n"
    "|             | \n"
    " |             |\n"
    "|_____________|_\n"
)

RIGHT_ENTRANCE_ART = (
    "  .-------.        \n"
    "  /         \\     \n"
    "|           |      \n"
    " \\          |     \n"
    "  \\          \\   \n"
    "   \\          \\  \n"
    "    \\          \\ \n"
    "     \\          \\\n"
)

MONSTER_ART = (
    "  /\\___/\\  \n"
    " ( o   o ) \n"
    " =(  V  )= \n"
    "  /     \\  "
)

TREASURE_ART = (
    "  .-----.  \n"
    " /_______\\ \n"
    " |  [$]  | \n"
    " '-------' "
)

CAVE_IN_ART = (
    "  (O) (o)  \n"
    " (o) (O)   \n"
    "(O)  (o)(O)\n"
    "###########"
)

EVENT_HINTS: dict[NodeEvent, str] = {
    NodeEvent.FORK: "",
    NodeEvent.MONSTER: " [!]",
    NodeEvent.TREASURE: " [$]",
    NodeEvent.CAVE_IN: " [X]",
}


class CaveScene:
    def __init__(self, on_exit_cave: Callable[[], None]) -> None:
        self._on_exit_cave = on_exit_cave

        self._max_hp: int = max(100, player.hp.get())
        player.hp.set(self._max_hp)

        self._current_node, self._occupied, self._walls = create_cave_entrance()
        self._visited: dict[tuple[int, int], DungeonNode] = {
            (0, 0): self._current_node
        }

        # Основной контейнер сцены
        self.root = Frame()
        self.root.size = UDim2(0.0, 76, 0.0, 24)
        self.root.position = UDim2(0.5, 0, 0.5, 0)
        self.root.anchor_point = Vector2(0.5, 0.5)
        self.root.color = (18, 18, 24)
        self.root.border_color = (100, 110, 140)
        self.root.corner_radius = 1

        # Верхняя панель статов (HP, Золото, Дистанция)
        self.stats_label = TextLabel()
        self.stats_label.parent = self.root
        self.stats_label.size = UDim2(1.0, -4, 0.0, 1)
        self.stats_label.position = UDim2(0.5, 0, 0.0, 1)
        self.stats_label.anchor_point = Vector2(0.5, 0.0)
        self.stats_label.text_color = (230, 210, 110)
        self.stats_label.border_size = 0
        self.stats_label.background_transparency = True

        # Лог событий пещеры
        self.status_label = TextLabel()
        self.status_label.parent = self.root
        self.status_label.size = UDim2(1.0, -4, 0.0, 2)
        self.status_label.position = UDim2(0.5, 0, 0.0, 3)
        self.status_label.anchor_point = Vector2(0.5, 0.0)
        self.status_label.text = "You entered a dark cave. What direction will you go?"
        self.status_label.text_color = (190, 200, 220)
        self.status_label.border_size = 0
        self.status_label.background_transparency = True

        # Виджет миникарты 5x5 в правом верхнем углу
        self.minimap_frame = Frame()
        self.minimap_frame.parent = self.root
        self.minimap_frame.size = UDim2(0.0, 13, 0.0, 7)
        self.minimap_frame.position = UDim2(1.0, -2, 0.0, 5)
        self.minimap_frame.anchor_point = Vector2(1.0, 0.0)
        self.minimap_frame.z_index = 4
        self.minimap_frame.color = (14, 16, 22)
        self.minimap_frame.border_color = (90, 105, 135)
        self.minimap_frame.corner_radius = 1

        self.minimap_label = TextLabel()
        self.minimap_label.parent = self.root
        self.minimap_label.size = UDim2(0.0, 13, 0.0, 7)
        self.minimap_label.position = UDim2(1.0, -2, 0.0, 5)
        self.minimap_label.anchor_point = Vector2(1.0, 0.0)
        self.minimap_label.z_index = 5
        self.minimap_label.color = (14, 16, 22)
        self.minimap_label.border_color = (90, 105, 135)
        self.minimap_label.corner_radius = 1
        self.minimap_label.text_color = (150, 210, 170)

        # Фоновый ASCII-арт пещеры (пустой, чисто для слоя)
        self.cave_art = ImageLabel()
        self.cave_art.parent = self.root
        self.cave_art.size = UDim2(0.0, 55, 0.0, 10)
        self.cave_art.position = UDim2(0.45, 0, 0.0, 10)
        self.cave_art.anchor_point = Vector2(0.5, 0.0)
        self.cave_art.z_index = 1
        self.cave_art.image = CAVE_FORK_ART
        self.cave_art.image_color = (165, 175, 195)
        self.cave_art.border_size = 0
        self.cave_art.background_transparency = True

        # --- Арты дверей (z_index=2, под кнопками) ---
        # Размеры подогнаны под реальные габариты ASCII-артов,
        # чтобы ничего не обрезалось.

        self.left_door_art = ImageLabel()
        self.left_door_art.parent = self.root
        self.left_door_art.size = UDim2(0.0, 19, 0.0, 8)
        self.left_door_art.position = UDim2(0.18, 0, 0.0, 6)
        self.left_door_art.anchor_point = Vector2(0.5, 0.0)
        self.left_door_art.z_index = 2
        self.left_door_art.image = LEFT_ENTRANCE_ART
        self.left_door_art.image_color = (165, 175, 195)
        self.left_door_art.border_size = 0
        self.left_door_art.background_transparency = True
        self.left_door_art.visible = False

        self.forward_door_art = ImageLabel()
        self.forward_door_art.parent = self.root
        self.forward_door_art.size = UDim2(0.0, 17, 0.0, 5)
        self.forward_door_art.position = UDim2(0.45, 0, 0.0, 6)
        self.forward_door_art.anchor_point = Vector2(0.5, 0.0)
        self.forward_door_art.z_index = 2
        self.forward_door_art.image = CENTER_ENTRANCE_ART
        self.forward_door_art.image_color = (165, 175, 195)
        self.forward_door_art.border_size = 0
        self.forward_door_art.background_transparency = True
        self.forward_door_art.visible = False

        self.right_door_art = ImageLabel()
        self.right_door_art.parent = self.root
        self.right_door_art.size = UDim2(0.0, 19, 0.0, 8)
        self.right_door_art.position = UDim2(0.72, 0, 0.0, 6)
        self.right_door_art.anchor_point = Vector2(0.5, 0.0)
        self.right_door_art.z_index = 2
        self.right_door_art.image = RIGHT_ENTRANCE_ART
        self.right_door_art.image_color = (165, 175, 195)
        self.right_door_art.border_size = 0
        self.right_door_art.background_transparency = True
        self.right_door_art.visible = False

        # Слот под центральной аркой для монстра, сундука или обвала
        self.encounter_art = ImageLabel()
        self.encounter_art.parent = self.root
        self.encounter_art.size = UDim2(0.0, 11, 0.0, 4)
        self.encounter_art.position = UDim2(0.45, 0, 0.0, 13)
        self.encounter_art.anchor_point = Vector2(0.5, 0.0)
        self.encounter_art.z_index = 4
        self.encounter_art.image = ""
        self.encounter_art.border_size = 0
        self.encounter_art.background_transparency = True
        self.encounter_art.visible = False

        self.left_btn = self._create_nav_btn(
            text="Left",
            x_scale=0.18,
            y_offset=15,
            on_click=lambda: self._go_branch("left"),
        )
        self.forward_btn = self._create_nav_btn(
            text="Straight",
            x_scale=0.45,
            y_offset=10,
            on_click=lambda: self._go_branch("forward"),
        )
        self.right_btn = self._create_nav_btn(
            text="Right",
            x_scale=0.72,
            y_offset=15,
            on_click=lambda: self._go_branch("right"),
        )

        # Кнопка НАЗАД в самом низу
        self.back_btn = self._create_nav_btn(
            text="BACK",
            x_scale=0.45,
            y_offset=19,
            on_click=self._go_back,
        )
        self.back_btn.size = UDim2(0.0, 18, 0.0, 3)

        self._update_ui()

    def _create_nav_btn(
        self,
        text: str,
        x_scale: float,
        y_offset: int,
        on_click: Callable[[], None],
    ) -> TextButton:
        btn = TextButton()
        btn.parent = self.root
        btn.size = UDim2(0.0, 13, 0.0, 3)
        btn.position = UDim2(x_scale, 0, 0.0, y_offset)
        btn.anchor_point = Vector2(0.5, 0.0)
        btn.z_index = 3
        btn.text = text
        btn.color = (35, 38, 50)
        btn.border_color = (130, 140, 175)
        btn.corner_radius = 1

        def on_enter() -> None:
            btn.color = (65, 75, 105)

        def on_leave() -> None:
            btn.color = (35, 38, 50)

        btn.mouse_enter.connect(on_enter)
        btn.mouse_leave.connect(on_leave)
        btn.clicked.connect(on_click)
        return btn

    def _go_branch(self, direction: str) -> None:
        if player.hp.get() <= 0:
            return

        next_node = self._current_node.branches.get(direction)
        if next_node is None:
            return

        self._current_node = next_node
        self._visited[(int(next_node.pos.x), int(next_node.pos.y))] = next_node
        self._process_node(next_node)
        self._update_ui()

    def _go_back(self) -> None:
        if player.hp.get() <= 0 or self._current_node.parent is None:
            player.hp.set(self._max_hp)
            self.destroy()
            self._on_exit_cave()
            return

        self._current_node = self._current_node.parent
        self.encounter_art.visible = False
        self.status_label.text = "You returned to the previous fork."
        self.status_label.text_color = (180, 190, 210)
        self._update_ui()

    def _process_node(self, node: DungeonNode) -> None:
        if node.event == NodeEvent.FORK:
            node.ensure_branches(self._occupied, self._walls)
            self.encounter_art.visible = False
            self.status_label.text = "You are at a fork in the path. Three dark tunnels lie ahead."
            self.status_label.text_color = (190, 200, 220)
            return

        if node.is_cleared:
            node.ensure_branches(self._occupied, self._walls)
            self.encounter_art.visible = False
            self.status_label.text = "Here is already cleared. You can proceed further."
            self.status_label.text_color = (150, 150, 160)
            return

        node.is_cleared = True

        if node.event == NodeEvent.MONSTER:
            dmg = max(1, node.monster_damage - player.armor.get())
            player.hp.set(max(0, player.hp.get() - dmg))
            self.encounter_art.image = MONSTER_ART
            self.encounter_art.image_color = (240, 80, 80)
            self.encounter_art.visible = True
            self.status_label.text = f"Dark creature attacked! You lost {dmg} HP!"
            self.status_label.text_color = (240, 90, 90)
            if player.hp.get() > 0:
                node.ensure_branches(self._occupied, self._walls)

        elif node.event == NodeEvent.TREASURE:
            reward = node.treasure_coins
            player.coins.set(player.coins.get() + reward)
            self.encounter_art.image = TREASURE_ART
            self.encounter_art.image_color = (255, 215, 70)
            self.encounter_art.visible = True
            if node.is_rich_chest:
                self.status_label.text = f"ANCIENT TREASURE! You found {reward} gold coins!"
            else:
                self.status_label.text = f"You opened a treasure chest! (+{reward} coins)"
            self.status_label.text_color = (255, 215, 70)
            node.ensure_branches(self._occupied, self._walls)

        elif node.event == NodeEvent.CAVE_IN:
            player.hp.set(max(0, player.hp.get() - 500))
            self.encounter_art.image = CAVE_IN_ART
            self.encounter_art.image_color = (160, 150, 140)
            self.encounter_art.visible = True
            self.status_label.text = "CAVE-IN! The cave ceiling collapsed (-500 HP). You died!"
            self.status_label.text_color = (255, 50, 50)

    def _get_branch_label(self, direction: str, base_name: str) -> str:
            branch = self._current_node.branches.get(direction)
            if branch is None or not player.has_lantern.get():
                return base_name
            if branch.is_cleared and branch.event != NodeEvent.FORK:
                return f"{base_name} [·]"
            return f"{base_name}{EVENT_HINTS[branch.event]}"

    def _render_minimap(self) -> str:
        cx, cy = int(self._current_node.pos.x), int(self._current_node.pos.y)
        visible_neighbors: dict[tuple[int, int], DungeonNode] = {}
        if player.has_lantern.get():
            for branch in self._current_node.branches.values():
                visible_neighbors[(int(branch.pos.x), int(branch.pos.y))] = branch

        rows: list[str] = []
        for dy in range(2, -3, -1):
            row_chars: list[str] = []
            for dx in range(-2, 3):
                coord = (cx + dx, cy + dy)
                if dx == 0 and dy == 0:
                    row_chars.append("@")
                elif coord == (0, 0):
                    row_chars.append("E")
                elif coord in self._visited:
                    row_chars.append("+")
                elif coord in visible_neighbors:
                    ev = visible_neighbors[coord].event
                    if ev == NodeEvent.TREASURE:
                        row_chars.append("$")
                    elif ev == NodeEvent.MONSTER:
                        row_chars.append("!")
                    elif ev == NodeEvent.CAVE_IN:
                        row_chars.append("X")
                    else:
                        row_chars.append("?")
                else:
                    if coord in self._walls:
                        row_chars.append("#")
                    else:
                        row_chars.append("·")
            rows.append(" ".join(row_chars))
        return "\n".join(rows)

    def _has_open_branch(self, branches: dict[str, DungeonNode], direction: str) -> bool:
        branch = branches.get(direction)
        if branch is None:
            return False
        # Дверь видна, только если в реальной позиции ветки из дерева нет стены
        if (int(branch.pos.x), int(branch.pos.y)) in self._walls:
            return False
        return True

    def _update_ui(self) -> None:
        is_alive = player.hp.get() > 0

        # Гарантируем, что ветки текущего узла построены,
        # иначе кнопки и двери могут не отобразиться для ещё не обработанного форка.
        if is_alive:
            self._current_node.ensure_branches(self._occupied, self._walls)

        self.stats_label.text = (
            f"HP: {player.hp.get()}   |   Coins: {player.coins.get()}   |   "
            f"Distance: {self._current_node.distance} m"
        )
        self.minimap_label.text = self._render_minimap()

        branches = self._current_node.branches if is_alive else {}

        # Синхронно обновляем видимость кнопок и артов дверей
        left_open = self._has_open_branch(branches, "left")
        forward_open = self._has_open_branch(branches, "forward")
        right_open = self._has_open_branch(branches, "right")

        self.left_btn.visible = left_open
        self.forward_btn.visible = forward_open
        self.right_btn.visible = right_open

        self.left_door_art.visible = left_open
        self.forward_door_art.visible = forward_open
        self.right_door_art.visible = right_open

        if left_open:
            self.left_btn.text = self._get_branch_label("left", "Left")
        if forward_open:
            self.forward_btn.text = self._get_branch_label("forward", "Forward")
        if right_open:
            self.right_btn.text = self._get_branch_label("right", "Right")

        if not is_alive:
            self.back_btn.text = "TO BASE"
        elif self._current_node.parent is None:
            self.back_btn.text = "EXIT"
        else:
            self.back_btn.text = "BACK"

    def destroy(self) -> None:
        self.left_btn.destroy()
        self.forward_btn.destroy()
        self.right_btn.destroy()
        self.back_btn.destroy()
        self.left_door_art.destroy()
        self.forward_door_art.destroy()
        self.right_door_art.destroy()
        self.minimap_label.destroy()
        self.minimap_frame.destroy()
        self.encounter_art.destroy()
        self.cave_art.destroy()
        self.status_label.destroy()
        self.stats_label.destroy()
        self.root.destroy()