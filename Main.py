import arcade
import arcade.gui
from arcade.camera import Camera2D

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 1000
SCREEN_TITLE = "Переключение TMX карт"

MAP_FILES = ["level1.tmx", "Main.tmx"]
CAMERA_SPEED = 300


class GameView(arcade.View):
    def __init__(self):
        super().__init__()
        self.tile_map = None
        self.scene = None
        self.current_index = 0

        self.camera = Camera2D()

        self.manager = arcade.gui.UIManager()
        self.manager.enable()

        self.button = arcade.gui.UIFlatButton(text="Сменить карту", width=200)
        self.button.on_click = self.on_switch_map

        self.anchor = arcade.gui.UIAnchorLayout()
        self.anchor.add(
            child=self.button,
            anchor_x="right",
            anchor_y="top",
            align_x=-20,
            align_y=-20,
        )
        self.manager.add(self.anchor)

        self.keys_pressed = set()
        self.load_map()

    def load_map(self):
        map_path = MAP_FILES[self.current_index]

        temp = arcade.load_tilemap(map_path, scaling=1.0)
        map_w = temp.width * temp.tile_width
        map_h = temp.height * temp.tile_height

        scale_x = self.window.width / map_w
        scale_y = self.window.height / map_h
        scaling = min(scale_x, scale_y)

        self.tile_map = arcade.load_tilemap(map_path, scaling=scaling)
        self.scene = arcade.Scene.from_tilemap(self.tile_map)

        offset_y = 5  # картинка вниз на 20 px
        self.camera.position = (
            map_w * scaling / 2,
            map_h * scaling / 2 + offset_y,
        )

    def on_switch_map(self, event):
        self.current_index = (self.current_index + 1) % len(MAP_FILES)
        self.load_map()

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