import arcade
import arcade.gui
from arcade.camera import Camera2D

CollideDisc = {"1": [
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [5,5,5,5,5,5,5,5,5,5,5,5,5,5,5],
    [5,0,0,0,0,0,0,0,0,0,0,0,0,4,5],
    [5,5,5,5,5,5,5,5,5,5,5,5,5,5,5],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
],
"2": [
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,5,5,5,5,5,5,5,5,5,5,5,5,5,0],
    [0,5,5,5,5,5,5,5,5,5,0,0,0,5,0],
    [0,5,0,0,0,0,0,0,0,5,0,4,0,5,0],
    [0,5,0,5,5,5,5,5,0,5,0,0,0,5,0],
    [0,5,0,5,7,0,0,5,0,5,5,9,5,5,0],
    [0,5,0,5,5,5,0,5,0,5,5,0,5,5,0],
    [0,5,0,0,0,5,0,0,0,0,0,0,5,5,0],
    [0,5,0,0,0,5,5,5,5,5,5,5,5,5,0],
    [0,5,5,5,5,5,5,5,5,5,5,5,5,5,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
],
"3": [
    [5,5,5,5,5,5,5,5,5,5,5,5,5,5,5],
    [5,0,0,0,0,0,0,0,0,0,0,0,0,4,5],
    [5,0,0,0,0,0,0,0,0,0,0,0,0,0,5],
    [5,9,5,5,5,5,5,5,5,5,5,5,5,5,5],
    [5,0,5,0,0,7,0,0,0,0,0,5,0,7,5],
    [5,0,5,0,0,5,5,5,0,5,5,5,0,0,5],
    [5,7,0,0,0,5,7,0,0,0,0,0,7,0,5],
    [5,0,0,5,5,5,0,5,5,5,5,5,5,0,5],
    [5,0,7,5,7,0,0,5,7,0,0,0,0,0,5],
    [5,5,5,5,0,5,5,5,0,0,0,7,0,0,5],
    [5,0,0,0,0,5,0,0,0,0,0,0,0,7,5],
    [5,0,7,5,5,5,5,5,5,5,0,5,5,5,5],
    [5,0,0,5,7,0,0,0,0,0,0,0,0,7,5],
    [5,0,0,5,0,0,0,0,7,0,0,0,0,0,5],
    [5,5,5,5,5,5,5,5,5,5,5,5,5,5,5],
]}

bg_music = arcade.load_sound("FonMusic.mp3")

arcade.play_sound(bg_music, loop=True, volume=0.2)

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 1000
SCREEN_TITLE = "Переключение TMX карт"

MAP_FILES = ["Main.tmx", "level1.tmx", "level2.tmx", "level3.tmx", "level4.tmx", "level5.tmx", "level6.tmx", "level7.tmx", "level8.tmx", "level9.tmx", "level10.tmx"]
CAMERA_SPEED = 300
STEP_TIME = 0.2  # задержка между шагами (сек)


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
        self.ColConnect = None
        self.summoveslev = 0
        self.KolMoney = 0

        self.SlimeStepSound = arcade.load_sound("SlimeStep.ogg")

        # Потайловое движение
        self.grid_x = 0
        self.grid_y = 0
        self.scaling = 1.0
        self.tile_w = 14
        self.tile_h = 14
        self.step_timer = 0.0

        # Текстуры героя по направлениям
        self.textures = {}

        self.camera = Camera2D()

        # --- GUI ---
        self.manager = arcade.gui.UIManager()
        self.manager.enable()

        # 10 кнопок "1".."10"
        self.map_buttons = []
        for i in range(1, 11):
            btn = arcade.gui.UIFlatButton(text=str(i), width=80, height=80)
            btn.on_click = self.make_map_handler(i)
            btn.visible = False
            self.map_buttons.append(btn)

        # Play / Quit
        self.button = arcade.gui.UIFlatButton(text="Play", width=400, height=100)
        self.button.on_click = self.on_SwitchMaps

        self.button2 = arcade.gui.UIFlatButton(text="Quit", width=400, height=100)
        self.button2.on_click = self.on_close

        self.buttonBack = arcade.gui.UIFlatButton(text="X", width=30, height=30)
        self.buttonBack.visible = False
        self.buttonBack.on_click = self.on_back

        # Горизонтальный ряд цифр
        self.num_box = arcade.gui.UIBoxLayout(vertical=False, space_between=10)
        for btn in self.map_buttons:
            self.num_box.add(btn)

        # Вертикальный блок: цифры + Play + Quit
        self.main_box = arcade.gui.UIBoxLayout(vertical=True, space_between=20)
        self.main_box.add(self.num_box)
        self.main_box.add(self.button)
        self.main_box.add(self.button2)

        self.anchor = arcade.gui.UIAnchorLayout()
        self.anchor.add(
            child=self.main_box,
            anchor_x="right",
            anchor_y="top",
            align_x=-30,
            align_y=-30,
        )
        self.anchor.add(
            child=self.buttonBack,
            anchor_x="left",
            anchor_y="top",
            align_x=10,
            align_y=-10,
        )
        self.manager.add(self.anchor)

        self.keys_pressed = set()
        self.load_map()

    # ---------- обработчики кнопок ----------
    def make_map_handler(self, number):
        def handler(event):
            self.current_index = number % len(MAP_FILES)
            for btn in self.map_buttons:
                btn.visible = False
            raw = CollideDisc[str(self.current_index)]
            self.ColConnect = [list(row) for row in reversed(raw)]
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
        self.ColConnect = None
        self.player = None
        self.tile_map = None
        self.scene = None
        self.summoveslev = 0
        self.KolMoney = 0
        self.load_map()

    # ---------- загрузка карты ----------
    # ---------- загрузка карты ----------
    def load_map(self):
        map_path = MAP_FILES[self.current_index]

        temp = arcade.load_tilemap(map_path, scaling=1.0)
        map_w = temp.width * temp.tile_width
        map_h = temp.height * temp.tile_height

        scale_x = self.window.width / map_w
        scale_y = self.window.height / map_h
        self.scaling = min(scale_x, scale_y)

        self.tile_map = arcade.load_tilemap(map_path, scaling=self.scaling)
        self.scene = arcade.Scene.from_tilemap(self.tile_map)

        self.camera.position = (
            map_w * self.scaling / 2,
            map_h * self.scaling / 2,
        )

        self.tile_w = self.tile_map.tile_width * self.scaling
        self.tile_h = self.tile_map.tile_height * self.scaling

        # --- параметры уровня ---
        self.player = None
        spawn = None
        if self.current_index == 1:
            spawn = (1, 8)
            self.KolMoney = 0
        elif self.current_index == 2:
            spawn = (2, 4)
            self.KolMoney = 1
        elif self.current_index == 3:
            spawn = (1, 1)
            self.KolMoney = 14
        # при желании: elif self.current_index == 4: spawn = (...) и т.д.

        # --- создание игрока (общее для всех уровней с персонажем) ---
        if spawn is not None:
            self.grid_x, self.grid_y = spawn

            if not self.textures:
                self.textures = {
                    "down": arcade.load_texture("SlimeDown.png"),
                    "up": arcade.load_texture("SlimeUp.png"),
                    "left": arcade.load_texture("SlimeRight.png"),
                    "right": arcade.load_texture("SlimeLeft.png"),
                }

            self.player = arcade.Sprite()
            self.player.texture = self.textures["down"]
            self.player.width = self.tile_w
            self.player.height = self.tile_h
            self.player.center_x = self.grid_x * self.tile_w + self.tile_w / 2
            self.player.center_y = self.grid_y * self.tile_h + self.tile_h / 2
            self.scene.add_sprite("Player", self.player)
            self.step_timer = 0.0

    # ---------- замена тайла монетки на траву ----------d
    def replace_tile_with_grass(self, gx, gy):
        if self.tile_map is None or self.scene is None:
            return

        tm_x = gx
        tm_y = self.tile_map.height - 1 - gy

        # 1) Убираем спрайт монетки прямо из sprite_list сцены
        coin_sprites = self.scene.get_sprite_list("EventCoins")  # ← было "Event"
        if coin_sprites is not None:
            expected_x = (tm_x + 0.5) * self.tile_w
            expected_y = (self.tile_map.height - tm_y - 0.5) * self.tile_h
            for sprite in list(coin_sprites):
                if (abs(sprite.center_x - expected_x) < self.tile_w / 2 and
                        abs(sprite.center_y - expected_y) < self.tile_h / 2):
                    coin_sprites.remove(sprite)
                    break

        # 2) На всякий случай обновим и data
        coin_layer = self.tile_map.get_tilemap_layer("EventCoins")  # ← было "Event"
        if coin_layer is not None and coin_layer.data is not None:
            coin_layer.data[tm_y][tm_x] = 0

    def replace_tile_with_Locker(self):
        """Убирает замок (gid=9) со сцены, когда все монеты собраны.
        Клетка становится ПРОХОДИМОЙ (0), иначе exit недостижим."""
        if self.tile_map is None or self.scene is None or self.ColConnect is None:
            return

        event_sprites = self.scene.get_sprite_list("EventCoins")  # ← было "Event"
        event_layer = self.tile_map.get_tilemap_layer("EventCoins")  # ← было "Event"
        if event_sprites is None:
            return

        map_h = self.tile_map.height

        for r, row in enumerate(self.ColConnect):
            for c, cell in enumerate(row):
                if cell != 9:
                    continue

                cx = c * self.tile_w + self.tile_w / 2
                cy = r * self.tile_h + self.tile_h / 2

                for sp in list(event_sprites):
                    if (abs(sp.center_x - cx) < self.tile_w / 2 and
                            abs(sp.center_y - cy) < self.tile_h / 2):
                        sp.remove_from_sprite_lists()
                        break

                self.ColConnect[r][c] = 0

                if event_layer is not None and event_layer.data is not None:
                    tm_y = map_h - 1 - r
                    event_layer.data[tm_y][c] = 0


    # ---------- отрисовка ----------
    def on_draw(self):
        self.clear(color=(52, 152, 219))
        self.camera.use()
        if self.scene:
            self.scene.draw()
        self.window.use()
        self.manager.draw()

    # ---------- ввод ----------
    def on_key_press(self, key, modifiers):
        self.keys_pressed.add(key)

    def on_key_release(self, key, modifiers):
        self.keys_pressed.discard(key)

    # ---------- обновление ----------
    def on_update(self, delta_time):
        # Камера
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

        # Потайловое движение персонажа
        if self.player:
            self.step_timer += delta_time
            if self.step_timer >= STEP_TIME:
                moved = False
                direction = None

                if arcade.key.A in self.keys_pressed:
                    cell = self.ColConnect[self.grid_y][self.grid_x - 1]
                    if cell == 4:
                        self.grid_x -= 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        self.window.show_view(FinalView(self.summoveslev, self.current_index))
                        return
                    elif cell != 5 and cell != 9:
                        self.grid_x -= 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        moved = True
                        direction = "left"

                elif arcade.key.D in self.keys_pressed:
                    cell = self.ColConnect[self.grid_y][self.grid_x + 1]
                    if cell == 4:
                        self.grid_x += 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        self.window.show_view(FinalView(self.summoveslev, self.current_index))
                        return
                    elif cell != 5 and cell != 9:
                        self.grid_x += 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        moved = True
                        direction = "right"

                elif arcade.key.W in self.keys_pressed:
                    cell = self.ColConnect[self.grid_y + 1][self.grid_x]
                    if cell == 4:
                        self.grid_y += 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        self.window.show_view(FinalView(self.summoveslev, self.current_index))
                        return
                    elif cell != 5 and cell != 9:
                        self.grid_y += 1
                        self.summoveslev += 1
                        moved = True
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        direction = "up"

                elif arcade.key.S in self.keys_pressed:
                    cell = self.ColConnect[self.grid_y - 1][self.grid_x]
                    if cell == 4:
                        self.grid_y -= 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        self.window.show_view(FinalView(self.summoveslev, self.current_index))
                        return
                    elif cell != 5 and cell != 9:
                        self.grid_y -= 1
                        self.summoveslev += 1
                        moved = True
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        direction = "down"

                if moved:
                    self.player.center_x = self.grid_x * self.tile_w + self.tile_w / 2
                    self.player.center_y = self.grid_y * self.tile_h + self.tile_h / 2
                    if direction and direction in self.textures:
                        self.player.texture = self.textures[direction]
                        self.player.width = self.tile_w
                        self.player.height = self.tile_h

                    # Если клетка 7 — монетка подобрана
                    if self.ColConnect[self.grid_y][self.grid_x] == 7:
                        self.KolMoney -= 1
                        self.ColConnect[self.grid_y][self.grid_x] = 0
                        self.replace_tile_with_grass(self.grid_x, self.grid_y)

                        if self.KolMoney == 0:
                            self.ColConnect[5][11] = 0
                            self.replace_tile_with_Locker()

                    self.step_timer = 0.0

    # ---------- изменение размера ----------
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