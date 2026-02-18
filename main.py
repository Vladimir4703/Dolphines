import arcade

from pyglet.graphics import Batch


SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 640
SCREEN_TITLE = "Dolphins in the sea"
TILE_SCALING = 1.0
DOLPHIN_SPEED = 7
DOLPHIN_SCALE = 0.4

CAMERA_LERP = 0.12


class GridGame(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title, antialiasing=True)
        arcade.set_background_color(arcade.color.SKY_BLUE)

        # Камеры: мир и GUI
        self.world_camera = arcade.camera.Camera2D()  # Камера для игрового мира
        self.gui_camera = arcade.camera.Camera2D()  # Камера для объектов интерфейса

        # Данные уровня
        self.tile_map = None

        # Слои с нашими спрайтами
        self.player_list = arcade.SpriteList()

        # Игрок
        self.player = None
        self.player1 = None
        self.player2 = None

        # Границы мира (по карте)
        self.world_width = SCREEN_WIDTH
        self.world_height = SCREEN_HEIGHT

        # Батч для текста
        self.batch = Batch()
        self.text_info = arcade.Text(
            "WASD/стрелки — движение",
            20, 20, arcade.color.BLACK, 14, batch=self.batch
        )

        self.on_key_pressed_set = set()

    def setup(self, map_path: str):
        # Загружаем уровень из TMX-файла
        self.tile_map = arcade.load_tilemap(map_path, scaling=TILE_SCALING)
        self.sea_list = self.tile_map.sprite_lists['water']
        self.wall_list = self.tile_map.sprite_lists['walls']
        self.collision_list = self.tile_map.sprite_lists['collision']

        # Уточняем размеры мира по карте
        self.world_width = self.tile_map.width * 64
        self.world_height = self.tile_map.height * 64

        # Создаём игроков
        self.player = arcade.Sprite('assets/dolphin.png', DOLPHIN_SCALE)
        self.player.center_x = self.world_width / 2
        self.player.center_y = self.world_height / 2
        self.player.scale_x = DOLPHIN_SCALE
        self.player_list.append(self.player)

        # Верхний
        self.player1 = arcade.Sprite('assets/dolphin.png', DOLPHIN_SCALE)
        self.player1.center_x = self.world_width / 2 - 100
        self.player1.center_y = self.world_height / 2 + 150
        self.player1.scale_x = DOLPHIN_SCALE
        self.player_list.append(self.player1)

        # Нижний
        self.player2 = arcade.Sprite('assets/dolphin.png', DOLPHIN_SCALE)
        self.player2.center_x = self.world_width / 2 - 100
        self.player2.center_y = self.world_height / 2 - 150
        self.player2.scale_x = DOLPHIN_SCALE
        self.player_list.append(self.player2)

        # Физический движок
        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player, self.collision_list
        )
        self.physics_engine1 = arcade.PhysicsEngineSimple(
            self.player1, self.collision_list
        )
        self.physics_engine2 = arcade.PhysicsEngineSimple(
            self.player2, self.collision_list
        )

    def on_key_press(self, key, modifiers):
        self.on_key_pressed_set.add(key)

    def on_key_release(self, key, modifiers):
        if key in self.on_key_pressed_set:
            self.on_key_pressed_set.remove(key)

    def on_update(self, dt: float):
        dx = 0
        dy = 0

        if arcade.key.LEFT in self.on_key_pressed_set or arcade.key.A in self.on_key_pressed_set:
            dx = -DOLPHIN_SPEED
            self.player.scale_x = -DOLPHIN_SCALE
            self.player1.scale_x = -DOLPHIN_SCALE
            self.player2.scale_x = -DOLPHIN_SCALE

        if arcade.key.RIGHT in self.on_key_pressed_set or arcade.key.D in self.on_key_pressed_set:
            dx = DOLPHIN_SPEED
            self.player.scale_x = DOLPHIN_SCALE
            self.player1.scale_x = DOLPHIN_SCALE
            self.player2.scale_x = DOLPHIN_SCALE

        if arcade.key.DOWN in self.on_key_pressed_set or arcade.key.S in self.on_key_pressed_set:
            dy = -DOLPHIN_SPEED

        if arcade.key.UP in self.on_key_pressed_set or arcade.key.W in self.on_key_pressed_set:
            dy = DOLPHIN_SPEED

        # сохраняем старые позиции
        old_positions = [
            (self.player.center_x, self.player.center_y),
            (self.player1.center_x, self.player1.center_y),
            (self.player2.center_x, self.player2.center_y),
        ]

        self.player.change_x = dx
        self.player.change_y = dy
        self.physics_engine.update()

        self.player1.center_x = self.player.center_x - 100
        self.player1.center_y = self.player.center_y + 150

        self.player2.center_x = self.player.center_x - 100
        self.player2.center_y = self.player.center_y - 150

        hit1 = arcade.check_for_collision_with_list(self.player1, self.collision_list)
        hit2 = arcade.check_for_collision_with_list(self.player2, self.collision_list)

        if hit1 or hit2:
            self.player.center_x, self.player.center_y = old_positions[0]
            self.player1.center_x, self.player1.center_y = old_positions[1]
            self.player2.center_x, self.player2.center_y = old_positions[2]

        position = (
            self.player.center_x,
            self.player.center_y
        )

        self.world_camera.position = arcade.math.lerp_2d(
            self.world_camera.position,
            position,
            CAMERA_LERP,
        )

    def on_draw(self):
        self.clear()

        # 1) Мир.
        self.world_camera.use()
        self.sea_list.draw()
        self.wall_list.draw()
        self.player_list.draw()

        # 2) GUI.
        self.gui_camera.use()

        self.batch.draw()


def setup_game(width=1024, height=640, title="Dolphins in the sea"):
    game = GridGame(width, height, title)
    game.setup('assets/tiled_map.tmx')
    return game


def main():
    setup_game(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    arcade.run()


if __name__ == "__main__":
    main()