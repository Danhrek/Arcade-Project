import arcade
import arcade.gui
from arcade.camera import Camera2D



SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 1000
SCREEN_TITLE = "Переключение TMX карт"

MAP_FILES = ["Main.tmx", "level1.tmx", "level2.tmx", "level3.tmx", "level4.tmx",
             "level5.tmx", "level6.tmx", "level7.tmx", "level8.tmx",
             "level9.tmx", "level10.tmx"]

CAMERA_SPEED = 300
STEP_TIME = 0.2   # задержка между шагами (сек)

# GID-ы из тайлсета Prev.tsx
GID_WALL = 5
GID_END = 4
GID_COIN = 7
GID_LOCKER = 9
GID_BLOCK = 10

SPAWN_POINTS = {
    1: (1, 8),
    2: (2, 4),
    3: (1, 1),
    4: (1, 7),
    5: (1, 1),
    6: (1, 1),
    7: (1, 1),
    8: (1, 1),
    9: (4, 9),
    10: (3, 8),
}

class FinalView(arcade.View):
    def __init__(self, moves, current_index):
        super().__init__()
        self.moves = moves
        self.current_index = current_index
        self.manager = arcade.gui.UIManager()
        self.manager.enable()

        self.label = arcade.gui.UILabel(
            text=f"Уровень пройден! Ходов: {self.moves}",
            font_size=40,
            text_color=arcade.color.WHITE,
            align="center",
        )
        self.btn_menu = arcade.gui.UIFlatButton(text="В меню", width=300, height=60)
        self.btn_menu.on_click = self.on_menu

        box = arcade.gui.UIBoxLayout(vertical=True, space_between=20)
        box.add(self.label)
        box.add(self.btn_menu)

        anchor = arcade.gui.UIAnchorLayout()
        anchor.add(child=box, anchor_x="center_x", anchor_y="center_y")
        self.manager.add(anchor)

    def on_draw(self):
        self.clear(color=(20, 20, 40))
        self.manager.draw()

    def on_menu(self, event):
        game_view = GameView()
        game_view.current_index = 0
        game_view.load_map()
        self.window.show_view(game_view)


class GameView(arcade.View):
    def __init__(self):
        super().__init__()
        self.tile_map = None
        self.scene = None
        self.player = None
        self.current_index = 0
        self.summoveslev = 0
        self.KolMoney = 0

        bg_music = arcade.load_sound("FonMusic.mp3")
        arcade.play_sound(bg_music, loop=True, volume=0.2)

        self.SlimeStepSound = arcade.load_sound("SlimeStep.ogg")

        self.grid_x = 0
        self.grid_y = 0
        self.scaling = 1.0
        self.tile_w = 29
        self.tile_h = 29
        self.step_timer = 0.0
        self.textures = {}

        self.camera = Camera2D()

        # Логическое состояние уровня (клетки считаются от низа карты, Y вверх)
        self.coin_cells = set()      # (gx, gy) — монеты
        self.locker_cells = set()    # (gx, gy) — замки́
        self.block_dict = {}         # (gx, gy) -> Sprite — толкаемые камни

        self.manager = arcade.gui.UIManager()
        self.manager.enable()

        self.map_buttons = []
        for i in range(1, 11):
            btn = arcade.gui.UIFlatButton(text=str(i), width=80, height=80)
            btn.on_click = self.make_map_handler(i)
            btn.visible = False
            self.map_buttons.append(btn)

        self.button = arcade.gui.UIFlatButton(text="Play", width=400, height=100)
        self.button.on_click = self.on_SwitchMaps

        self.button2 = arcade.gui.UIFlatButton(text="Quit", width=400, height=100)
        self.button2.on_click = self.on_close

        self.buttonBack = arcade.gui.UIFlatButton(text="X", width=30, height=30)
        self.buttonBack.visible = False
        self.buttonBack.on_click = self.on_back

        self.num_box = arcade.gui.UIBoxLayout(vertical=False, space_between=10)
        for btn in self.map_buttons:
            self.num_box.add(btn)

        self.main_box = arcade.gui.UIBoxLayout(vertical=True, space_between=20)
        self.main_box.add(self.num_box)
        self.main_box.add(self.button)
        self.main_box.add(self.button2)

        self.anchor = arcade.gui.UIAnchorLayout()
        self.anchor.add(child=self.main_box, anchor_x="right", anchor_y="top",
                        align_x=-30, align_y=-30)
        self.anchor.add(child=self.buttonBack, anchor_x="left", anchor_y="top",
                        align_x=10, align_y=-10)
        self.manager.add(self.anchor)

        self.keys_pressed = set()
        self.load_map()

    # ---------- GUI ----------

    def make_map_handler(self, number):
        def handler(event):
            self.current_index = number % len(MAP_FILES)
            for btn in self.map_buttons:
                btn.visible = False
            self.buttonBack.visible = True
            self.load_map()
        return handler

    def on_SwitchMaps(self, event):
        self.button.visible = False
        self.button2.visible = False
        for btn in self.map_buttons:
            btn.visible = True

    def on_close(self, event):
        arcade.close_window()

    def on_back(self, event):
        self.current_index = 0
        self.button.visible = True
        self.button2.visible = True
        self.buttonBack.visible = False
        self.load_map()

    # ---------- утилиты карты ----------

    def _tm_y(self, gy):
        """Перевод Y-вверх (arcade) в Y-вниз (Tiled)."""
        return self.tile_map.height - 1 - gy

    def _cell_collision(self, gx, gy):
        layer = self.tile_map.get_tilemap_layer("collision")
        if not layer or layer.data is None:
            return 0
        tm_y = self._tm_y(gy)
        if 0 <= tm_y < len(layer.data) and 0 <= gx < len(layer.data[tm_y]):
            return layer.data[tm_y][gx]
        return GID_WALL  # за пределами карты — стена

    def _cell_has_end(self, gx, gy):
        layer = self.tile_map.get_tilemap_layer("end_level")
        if not layer or layer.data is None:
            return False
        tm_y = self._tm_y(gy)
        if 0 <= tm_y < len(layer.data) and 0 <= gx < len(layer.data[tm_y]):
            return layer.data[tm_y][gx] == GID_END
        return False

    def _cell_state(self, gx, gy):
        """Комбинированное состояние клетки — аналог старого CollideDisc:
        0 = пусто, 4 = финиш, 5 = стена, 7 = монета, 9 = замок, 10 = камень."""
        col = self._cell_collision(gx, gy)
        if col != 0:
            return col
        if self._cell_has_end(gx, gy):
            return GID_END
        if (gx, gy) in self.coin_cells:
            return GID_COIN
        if (gx, gy) in self.locker_cells:
            return GID_LOCKER
        if (gx, gy) in self.block_dict:
            return GID_BLOCK
        return 0

    # ---------- загрузка карты ----------

    def load_map(self):
        map_path = MAP_FILES[self.current_index]

        temp = arcade.load_tilemap(map_path, scaling=1.0)
        map_w = temp.width * temp.tile_width
        map_h = temp.height * temp.tile_height
        self.scaling = min(self.window.width / map_w, self.window.height / map_h)

        self.tile_map = arcade.load_tilemap(map_path, scaling=self.scaling)
        self.scene = arcade.Scene.from_tilemap(self.tile_map)

        self.tile_w = self.tile_map.tile_width * self.scaling
        self.tile_h = self.tile_map.tile_height * self.scaling
        self.camera.position = (map_w * self.scaling / 2, map_h * self.scaling / 2)

        # ---- Монеты и замки́ ----
        self.coin_cells = set()
        self.locker_cells = set()
        self.KolMoney = 0

        coins_layer = self.tile_map.get_tilemap_layer("EventCoins")
        if coins_layer and coins_layer.data:
            for tm_y, row in enumerate(coins_layer.data):
                for x, gid in enumerate(row):
                    gy = self.tile_map.height - 1 - tm_y
                    if gid == GID_COIN:
                        self.coin_cells.add((x, gy))
                        self.KolMoney += 1
                    elif gid == GID_LOCKER:
                        self.locker_cells.add((x, gy))

        # ---- Толкаемые камни ----
        self.block_dict = {}
        block_layer = self.tile_map.get_tilemap_layer("EventBlock")
        if block_layer and block_layer.data:
            for tm_y, row in enumerate(block_layer.data):
                for x, gid in enumerate(row):
                    if gid == GID_BLOCK:
                        gy = self.tile_map.height - 1 - tm_y
                        sprite = arcade.Sprite("TheRock.png", scale=1.0)
                        sprite.width = self.tile_w
                        sprite.height = self.tile_h
                        sprite.center_x = (x + 0.5) * self.tile_w
                        sprite.center_y = (gy + 0.5) * self.tile_h
                        self.block_dict[(x, gy)] = sprite
                        self.scene.add_sprite("Blocks", sprite)

        # ---- Игрок ----
        self.player = None
        self.summoveslev = 0

        if self.current_index in SPAWN_POINTS:
            if not self.textures:
                self.textures = {
                    "down": arcade.load_texture("SlimeDown.png"),
                    "up": arcade.load_texture("SlimeUp.png"),
                    "left": arcade.load_texture("SlimeRight.png"),
                    "right": arcade.load_texture("SlimeLeft.png"),
                }
            sx, sy = SPAWN_POINTS[self.current_index]
            self.grid_x, self.grid_y = sx, sy

            self.player = arcade.Sprite()
            self.player.texture = self.textures["down"]
            self.player.width = self.tile_w
            self.player.height = self.tile_h
            self.player.center_x = (sx + 0.5) * self.tile_w
            self.player.center_y = (sy + 0.5) * self.tile_h
            self.scene.add_sprite("Player", self.player)
            self.step_timer = 0.0

    # ---------- логика шага ----------

    def _remove_event_sprite_at(self, gx, gy, layer_name="EventCoins"):
        """Убрать спрайт-событие и обнулить клетку на слое."""
        layer = self.tile_map.get_tilemap_layer(layer_name)
        tm_y = self._tm_y(gy)
        if layer and layer.data and 0 <= tm_y < len(layer.data):
            layer.data[tm_y][gx] = 0

        sprite_list = self.scene.get_sprite_list(layer_name)
        if sprite_list:
            cx = (gx + 0.5) * self.tile_w
            cy = (gy + 0.5) * self.tile_h
            for sp in list(sprite_list):
                if (abs(sp.center_x - cx) < self.tile_w / 2 and
                        abs(sp.center_y - cy) < self.tile_h / 2):
                    sp.remove_from_sprite_lists()
                    break

    def _collect_coin(self, gx, gy):
        self.coin_cells.discard((gx, gy))
        self._remove_event_sprite_at(gx, gy, "EventCoins")
        self.KolMoney -= 1
        if self.KolMoney <= 0:
            self._unlock_lockers()

    def _unlock_lockers(self):
        for (gx, gy) in list(self.locker_cells):
            self._remove_event_sprite_at(gx, gy, "EventCoins")
        self.locker_cells.clear()

    def _try_push_block(self, bx_old, by_old, bx_new, by_new):
        # Камень можно толкать ТОЛЬКО на полностью пустую клетку (0).
        if self._cell_state(bx_new, by_new) != 0:
            return False

        sprite = self.block_dict.pop((bx_old, by_old))
        sprite.center_x = (bx_new + 0.5) * self.tile_w
        sprite.center_y = (by_new + 0.5) * self.tile_h
        self.block_dict[(bx_new, by_new)] = sprite
        return True

    def _try_move(self, dx, dy):
        """Пробует шагнуть на одну клетку. Возвращает True, если шаг удался."""
        if not self.player:
            return False

        nx, ny = self.grid_x + dx, self.grid_y + dy
        state = self._cell_state(nx, ny)

        if state == GID_WALL:
            return False
        if state == GID_LOCKER:
            return False
        if state == GID_BLOCK:
            # камень — пробуем толкнуть
            if not self._try_push_block(nx, ny, nx + dx, ny + dy):
                return False

        # сам шаг
        self.grid_x = nx
        self.grid_y = ny
        self.summoveslev += 1
        self.player.center_x = (nx + 0.5) * self.tile_w
        self.player.center_y = (ny + 0.5) * self.tile_h

        # направление/текстура
        if dx < 0:
            self.player.texture = self.textures["left"]
        elif dx > 0:
            self.player.texture = self.textures["right"]
        elif dy > 0:
            self.player.texture = self.textures["up"]
        elif dy < 0:
            self.player.texture = self.textures["down"]
        self.player.width = self.tile_w
        self.player.height = self.tile_h

        arcade.play_sound(self.SlimeStepSound, volume=0.2)

        # подобрали монету?
        if (nx, ny) in self.coin_cells:
            self._collect_coin(nx, ny)

        # дошли до финиша?
        if self._cell_has_end(nx, ny):
            self.window.show_view(FinalView(self.summoveslev, self.current_index))

        return True

    # ---------- отрисовка / ввод / обновление ----------

    def on_draw(self):
        self.clear(color=(52, 152, 219))
        self.camera.use()
        if self.scene:
            self.scene.draw()
        self.window.use()
        self.manager.draw()

    def on_key_press(self, key, modifiers):
        self.keys_pressed.add(key)

    def on_key_release(self, key, modifiers):
        self.keys_pressed.discard(key)

    def on_update(self, delta_time):
        # камера
        speed = CAMERA_SPEED * delta_time
        x, y = self.camera.position
        if arcade.key.LEFT in self.keys_pressed:
            x -= speed
        if arcade.key.RIGHT in self.keys_pressed:
            x += speed
        if arcade.key.UP in self.keys_pressed:
            y += speed
        if arcade.key.DOWN in self.keys_pressed:
            y -= speed
        self.camera.position = (x, y)

        if not self.player:
            return

        self.step_timer += delta_time
        if self.step_timer >= STEP_TIME:
            moved = False
            if arcade.key.A in self.keys_pressed:
                moved = self._try_move(-1, 0)
            elif arcade.key.D in self.keys_pressed:
                moved = self._try_move(1, 0)
            elif arcade.key.W in self.keys_pressed:
                moved = self._try_move(0, 1)
            elif arcade.key.S in self.keys_pressed:
                moved = self._try_move(0, -1)

            if moved:
                self.step_timer = 0.0

    def on_resize(self, width, height):
        super().on_resize(width, height)
        if self.tile_map is not None:
            self.load_map()


def main():
    window = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    game_view = GameView()
    window.show_view(game_view)
    arcade.run()


if __name__ == "__main__":
    main()