import random
from enum import Enum

from lib.vector import Vector2

class NodeEvent(Enum):
    FORK = "fork"
    MONSTER = "monster"
    TREASURE = "treasure"
    CAVE_IN = "cave_in"

DIRECTION_OFFSETS: dict[str, Vector2] = {
    "left": Vector2(-1, 0),
    "forward": Vector2(0, 1),
    "right": Vector2(1, 0),
}

EVENT_POOL: list[NodeEvent] = [
    NodeEvent.FORK,
    NodeEvent.MONSTER,
    NodeEvent.TREASURE,
    NodeEvent.CAVE_IN,
]

def get_weights_for_distance(distance: int) -> list[int]:
    """The further from the entrance of the cave, the fewer empty forks and more events."""
    fork_weight = max(25, 55 - distance * 2)
    monster_weight = 22 + distance * 2
    treasure_weight = 18 + distance * 2
    cave_in_weight = 1 + (distance // 5)
    return [fork_weight, monster_weight, treasure_weight, cave_in_weight]

class DungeonNode:
    def __init__(
        self,
        event: NodeEvent,
        parent: DungeonNode | None = None,
        pos: Vector2 | None = None,
    ) -> None:
        self.event = event
        self.parent = parent
        self.pos: Vector2 = pos if pos is not None else Vector2(0, 0)
        self.distance: int = int(self.pos.magnitude)
        self.is_cleared: bool = event == NodeEvent.FORK
        self.branches: dict[str, DungeonNode] = {}

        # Pre-calculate monster strength and treasure value based on distance from entrance
        self.monster_damage: int = 0
        self.treasure_coins: int = 0
        self.is_rich_chest: bool = False

        if event == NodeEvent.MONSTER:
            base_dmg = 15 + self.distance * 5
            self.monster_damage = random.randint(int(base_dmg * 0.8), int(base_dmg * 1.2))
        elif event == NodeEvent.TREASURE:
            base_coins = 10 + self.distance * 5
            self.is_rich_chest = random.random() < 0.15
            multiplier = 2 if self.is_rich_chest else 1
            self.treasure_coins = random.randint(base_coins, base_coins + 8) * multiplier

    def ensure_branches(
        self,
        occupied: set[tuple[int, int]],
        walls: set[tuple[int, int]] | None = None,
    ) -> None:
        """Генерирует от 0 до 3 проходов в ещё не занятые клетки карты."""
        if self.branches:
            return

        # Находим все свободные направления вокруг текущего узла
        available: list[tuple[str, Vector2, tuple[int, int]]] = []
        for direction, offset in DIRECTION_OFFSETS.items():
            next_pos = self.pos + offset
            coord = (int(next_pos.x), int(next_pos.y))
            if coord not in occupied:
                available.append((direction, next_pos, coord))

        if not available:
            return

        # На самом входе (0, 0) всегда открываем все 3 прохода
        if self.parent is None:
            chosen_dirs = available
        else:
            # Веса для количества проходов: 0 (тупик), 1 (коридор), 2, 3
            branch_count = random.choices([0, 1, 2, 3], weights=[15, 45, 30, 10], k=1)[0]
            branch_count = min(branch_count, len(available))
            chosen_dirs = random.sample(available, k=branch_count)

        chosen_coords: set[tuple[int, int]] = set()
        for direction, next_pos, coord in chosen_dirs:
            occupied.add(coord)
            chosen_coords.add(coord)
            next_distance = int(next_pos.magnitude)
            weights = get_weights_for_distance(next_distance)
            chosen_event = random.choices(EVENT_POOL, weights=weights, k=1)[0]
            self.branches[direction] = DungeonNode(
                event=chosen_event,
                parent=self,
                pos=next_pos,
            )

        # Не выбранные свободные соседние клетки становятся стенами лабиринта
        if walls is not None:
            for direction, next_pos, coord in available:
                if coord not in chosen_coords:
                    # Не помечаем как стену клетку, где находится родительский узел
                    if self.parent is not None and coord == (
                        int(self.parent.pos.x),
                        int(self.parent.pos.y),
                    ):
                        continue
                    walls.add(coord)

def create_cave_entrance() -> tuple[DungeonNode, set[tuple[int, int]], set[tuple[int, int]]]:
    """Creates the initial entrance to the cave at position (0, 0) and tracks occupied tiles and walls."""
    occupied: set[tuple[int, int]] = {(0, 0)}
    walls: set[tuple[int, int]] = set()
    entrance = DungeonNode(event=NodeEvent.FORK, parent=None, pos=Vector2(0, 0))
    entrance.ensure_branches(occupied, walls)
    return entrance, occupied, walls
