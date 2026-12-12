import time

from app.cave_scene import CaveScene
from app.hub_menu import HubMenu
from app.menu import MainMenu
from app.shop_menu import ShopMenu
from lib.ui import get_terminal_size, mark_dirty, update_gui
from lib.vector import Vector2
from services.input_service import KeyCode, input_service


def main() -> None:
    input_service.start()
    running = True
    current_menu: MainMenu | None = None
    current_hub: HubMenu | None = None
    current_shop: ShopMenu | None = None

    def stop_game() -> None:
        nonlocal running
        running = False

    def on_key_down(key: int, _char: str) -> None:
        if key == KeyCode.ESCAPE:
            stop_game()

    input_service.key_down.connect(on_key_down)

    mouse_down_flag = False
    mouse_up_flag = False

    def on_lmb_down(_pos: Vector2) -> None:
        nonlocal mouse_down_flag
        mouse_down_flag = True

    def on_lmb_up(_pos: Vector2) -> None:
        nonlocal mouse_up_flag
        mouse_up_flag = True

    input_service.mouse_button_1_down.connect(on_lmb_down)
    input_service.mouse_button_1_up.connect(on_lmb_up)

    def clear_menus() -> None:
        nonlocal current_menu, current_hub, current_shop
        if current_menu is not None:
            current_menu.destroy()
            current_menu = None
        if current_hub is not None:
            current_hub.destroy()
            current_hub = None
        if current_shop is not None:
            current_shop.destroy()
            current_shop = None

    def open_main_menu() -> None:
        nonlocal current_menu
        clear_menus()
        current_menu = MainMenu(on_play=open_hub, on_exit=stop_game)

    def open_hub() -> None:
        nonlocal current_hub
        clear_menus()
        current_hub = HubMenu(
            on_dungeon=start_dungeon,
            on_shop=open_shop,
            on_back=open_main_menu,
        )

    def open_shop() -> None:
        nonlocal current_shop
        clear_menus()
        current_shop = ShopMenu(on_back=open_hub)

    def start_dungeon() -> None:
        clear_menus()
        CaveScene(on_exit_cave=open_hub)

    try:
        open_main_menu()

        last_size = get_terminal_size()
        while running:
            current_size = get_terminal_size()
            if current_size != last_size:
                last_size = current_size
                mark_dirty()

            mouse_down_flag = False
            mouse_up_flag = False
            input_service.poll()

            update_gui(
                input_service.get_mouse_location(),
                mouse_down_flag,
                mouse_up_flag,
            )
            time.sleep(1 / 60)

    finally:
        input_service.stop()


if __name__ == "__main__":
    main()