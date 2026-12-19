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
        """Возвращает обработчик для кнопки с номером number (1..10)."""
        def handler(event):
            self.current_index = number % len(MAP_FILES)
            for btn in self.map_buttons:
                btn.visible = False
            self.ColConnect = CollideDisc[str(self.current_index)]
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
        self.load_map()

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

        # Персонаж только на level1
        self.player = None
        if self.current_index == 1:
            self.grid_x = 1
            self.grid_y = 8

            # Загружаем текстуры по направлениям
            self.textures = {
                "down":  arcade.load_texture("SlimeDown.png"),
                "up":    arcade.load_texture("SlimeUp.png"),
                "left":  arcade.load_texture("SlimeRight.png"),
                "right": arcade.load_texture("SlimeLeft.png"),
            }

            self.player = arcade.Sprite()
            self.player.texture = self.textures["down"]  # стартовое направление
            self.player.width = self.tile_w
            self.player.height = self.tile_h

            self.player.center_x = self.grid_x * self.tile_w + self.tile_w / 2
            self.player.center_y = self.grid_y * self.tile_h + self.tile_h / 2

            self.scene.add_sprite("Player", self.player)
            self.step_timer = 0.0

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
                    cell = self.ColConnect[self.grid_y - 2][self.grid_x - 1]
                    if cell == 4:
                        self.grid_x -= 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        self.window.show_view(FinalView(self.summoveslev, self.current_index))
                        return
                    elif cell != 5:
                        self.grid_x -= 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        moved = True
                        direction = "left"

                elif arcade.key.D in self.keys_pressed:
                    cell = self.ColConnect[self.grid_y - 2][self.grid_x + 1]
                    if cell == 4:
                        self.grid_x += 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        self.window.show_view(FinalView(self.summoveslev, self.current_index))
                        return
                    elif cell != 5:
                        self.grid_x += 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        moved = True
                        direction = "right"

                elif arcade.key.W in self.keys_pressed:
                    cell = self.ColConnect[self.grid_y - 1][self.grid_x]
                    if cell == 4:
                        self.grid_y += 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        self.window.show_view(FinalView(self.summoveslev, self.current_index))
                        return
                    elif cell != 5:
                        self.grid_y += 1
                        self.summoveslev += 1
                        moved = True
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        direction = "up"

                elif arcade.key.S in self.keys_pressed:
                    cell = self.ColConnect[self.grid_y - 3][self.grid_x]
                    if cell == 4:
                        self.grid_y -= 1
                        self.summoveslev += 1
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        self.window.show_view(FinalView(self.summoveslev, self.current_index))
                        return
                    elif cell != 5:
                        self.grid_y -= 1
                        self.summoveslev += 1
                        moved = True
                        arcade.play_sound(self.SlimeStepSound, volume=0.2)
                        direction = "down"

                if moved:
                    self.grid_x = max(0, min(self.tile_map.width - 1, self.grid_x))
                    self.grid_y = max(0, min(self.tile_map.height - 1, self.grid_y))

                    self.player.center_x = self.grid_x * self.tile_w + self.tile_w / 2
                    self.player.center_y = self.grid_y * self.tile_h + self.tile_h / 2

                    # Меняем текстуру в зависимости от направления
                    if direction and direction in self.textures:
                        self.player.texture = self.textures[direction]
                        self.player.width = self.tile_w
                        self.player.height = self.tile_h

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