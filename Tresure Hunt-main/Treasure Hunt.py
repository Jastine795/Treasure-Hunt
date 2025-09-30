import os
import random
import math
import pygame
from os import listdir
from os.path import isfile, join

pygame.init()
pygame.display.set_caption("Treasure Hunts")
pygame.mixer.init()

# Sound effects
key_collect_sound = pygame.mixer.Sound("assets/Sounds/item-collected.mp3")
game_over_sound = pygame.mixer.Sound("assets/Sounds/game-over-kid.mp3")
level_complete_sound = pygame.mixer.Sound("assets/Sounds/game-level-complete.mp3")
chest_open_sound = pygame.mixer.Sound("assets/Sounds/chest-opening.mp3")

key_collect_sound.set_volume(0.5)
game_over_sound.set_volume(0.5)
level_complete_sound.set_volume(0.5)
chest_open_sound.set_volume(0.5)

# Constants
WIDTH, HEIGHT = 1000, 800
FPS = 60
PLAYER_VEL = 5

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BROWN = (139, 69, 19)
GREEN = (0, 255, 0)
RED = (255, 0, 0)

TITLE_FONT = pygame.font.SysFont("Poppins", 64, bold=True)   # gamay ra kaysa 72
MSG_FONT   = pygame.font.SysFont("Poppins", 36, bold=False)  # dili na bold para mas smooth
UI_FONT    = pygame.font.SysFont("Poppins", 26, bold=False)  # gamay ra, dili na bold
MAIN_FONT  = pygame.font.SysFont("Poppins", 32, bold=False)  # gamay ug mas readable


window = pygame.display.set_mode((WIDTH, HEIGHT))

def flip(sprites):
    return [pygame.transform.flip(sprite, True, False) for sprite in sprites]

def load_sprite_sheets(dir1, dir2, width, height, direction=False):
    path = join("assets", dir1, dir2)
    images = [f for f in listdir(path) if isfile(join(path, f))]
    all_sprites = {}
    for image in images:
        sprite_sheet = pygame.image.load(join(path, image)).convert_alpha()
        sprites = []
        for i in range(sprite_sheet.get_width() // width):
            surface = pygame.Surface((width, height), pygame.SRCALPHA, 32)
            rect = pygame.Rect(i * width, 0, width, height)
            surface.blit(sprite_sheet, (0, 0), rect)
            sprites.append(pygame.transform.scale2x(surface))
        name = image.replace(".png", "")
        if direction:
            all_sprites[name + "_right"] = sprites
            all_sprites[name + "_left"] = flip(sprites)
        else:
            all_sprites[name] = sprites
    return all_sprites

def get_block(size):
    path = join("assets", "Terrain", "desert_terrain_tile.png")
    image = pygame.image.load(path).convert_alpha()
    surface = pygame.Surface((size, size), pygame.SRCALPHA, 32)
    rect = pygame.Rect(96, 0, size, size)
    surface.blit(image, (0, 0), rect)
    return pygame.transform.scale2x(surface)

def draw_text_with_outline(window, text, font, pos, text_color, outline_color, outline_width=4):
    x, y = pos
    for dx in range(-outline_width, outline_width + 1):
        for dy in range(-outline_width, outline_width + 1):
            if dx or dy:
                outline = font.render(text, True, outline_color)
                window.blit(outline, (x + dx, y + dy))
    window.blit(font.render(text, True, text_color), pos)

def get_background(name):
    image = pygame.image.load(join("assets", "Background", name))
    _, _, width, height = image.get_rect()
    tiles = [(i * width, j * height) for i in range(WIDTH // width + 1) for j in range(HEIGHT // height + 1)]
    return tiles, image

def get_scaled_background(name):
    path = join("assets", "Background", name)
    return pygame.transform.scale(pygame.image.load(path).convert_alpha(), (WIDTH, HEIGHT))


# ---------------- SCREENS ----------------
def welcome_screen(window):
    bg = get_scaled_background("treasure_scene.png")
    waiting = True
    while waiting:
        window.blit(bg, (0, 0))
        draw_text_with_outline(window, "Welcome to Treasure Hunt!", TITLE_FONT,
                               (WIDTH // 2 - 350, HEIGHT // 2 - 100), BROWN, WHITE, 6)
        draw_text_with_outline(window, "Press any key to start", MSG_FONT,
                               (WIDTH // 2 - 180, HEIGHT // 2 + 50), BROWN, WHITE, 4)
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
            if event.type == pygame.KEYDOWN:
                waiting = False


def storyline_screen(window):
    bg = get_scaled_background("treasure_scene.png")
    waiting = True
    while waiting:
        window.blit(bg, (0, 0))
        draw_text_with_outline(window, "Storyline", TITLE_FONT, (WIDTH // 2 - 120, 150), BROWN, WHITE, 5)
        storyline = [
            "You are the brave Ninja Frog!",
            "Your mission: collect all keys hidden across the desert.",
            "Beware of enemies and traps along the way.",
            "Unlock the treasure chest to complete your quest!"
        ]
        for i, line in enumerate(storyline):
            draw_text_with_outline(window, line, MSG_FONT, (120, 280 + i * 60), BROWN, WHITE, 3)
        draw_text_with_outline(window, "Press any key to continue", MSG_FONT,
                               (WIDTH // 2 - 180, HEIGHT - 150), BROWN, WHITE, 4)
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
            if event.type == pygame.KEYDOWN:
                waiting = False


def instructions_screen(window):
    bg = get_scaled_background("treasure_scene.png")
    waiting = True
    while waiting:
        window.blit(bg, (0, 0))
        draw_text_with_outline(window, "Instructions", TITLE_FONT, (WIDTH // 2 - 160, 120), BROWN, WHITE, 5)
        instructions = [
            "Arrow Keys  -  Move",
            "Space       -  Jump (Double Jump requires Wings)",
            "F           -  Shoot",
            "E           -  Unlock Chest (when nearby)",
            "Collect keys to open the chest. Collect wings to double-jump."
        ]
        for i, line in enumerate(instructions):
            draw_text_with_outline(window, line, MSG_FONT, (120, 260 + i * 60), BROWN, WHITE, 3)
        draw_text_with_outline(window, "Press any key to start the game", MSG_FONT,
                               (WIDTH // 2 - 240, HEIGHT - 120), BROWN, WHITE, 4)
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
            if event.type == pygame.KEYDOWN:
                waiting = False


def game_over_screen(window, score):
    bg = get_scaled_background("treasure_scene.png")
    window.blit(bg, (0, 0))
    draw_text_with_outline(window, "GAME OVER", TITLE_FONT, (WIDTH // 2 - 180, HEIGHT // 2 - 100), RED, WHITE, 6)
    draw_text_with_outline(window, f"Final Score: {score}", MAIN_FONT, (WIDTH // 2 - 140, HEIGHT // 2), WHITE, BLACK, 3)
    draw_text_with_outline(window, "Play again? Press any key...", MAIN_FONT, (WIDTH // 2 - 220, HEIGHT // 2 + 80), WHITE, BLACK, 3)
    pygame.display.update()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
            if event.type == pygame.KEYDOWN:
                waiting = False


def level_complete_screen(window, score):
    # Reusable level-complete screen (waits for a key press)
    bg = get_scaled_background("desert_background.png")
    window.blit(bg, (0, 0))
    draw_text_with_outline(window, "LEVEL COMPLETE!", TITLE_FONT, (WIDTH // 2 - 240, HEIGHT // 2 - 100), GREEN, WHITE, 6)
    draw_text_with_outline(window, f"Score: {score}", MAIN_FONT, (WIDTH // 2 - 140, HEIGHT // 2), WHITE, BLACK, 3)
    draw_text_with_outline(window, "You completed this level!", MAIN_FONT, (WIDTH // 2 - 190, HEIGHT // 2 + 60), WHITE, BLACK, 3)
    draw_text_with_outline(window, "Press any key to proceed", MAIN_FONT, (WIDTH // 2 - 200, HEIGHT // 2 + 120), WHITE, BLACK, 3)
    pygame.display.update()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
            if event.type == pygame.KEYDOWN:
                waiting = False


# ---------------- HUD ----------------
def draw_hud(window, player, heart_img):
    score_text = UI_FONT.render(f"Score: {player.score} / {player.total_keys}", True, WHITE)
    wings_text = UI_FONT.render(f"Wings: {player.wings}", True, WHITE)
    window.blit(score_text, (30, 30))
    window.blit(wings_text, (30, 110))
    for i in range(player.lives):
        window.blit(heart_img, (30 + i * 36, 70))


# ---------------- ENTITIES ----------------
class Player(pygame.sprite.Sprite):
    GRAVITY = 1
    SPRITES = load_sprite_sheets("MainCharacters", "NinjaFrog", 32, 32, True)
    ANIMATION_DELAY = 3

    def __init__(self, x, y, width, height):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.x_vel = 0
        self.y_vel = 0
        self.direction = "right"
        self.animation_count = 0
        self.fall_count = 0
        self.jump_count = 0  # 0 = on ground (can jump), 1 = used first jump (can double if wings)
        self.hit = False
        self.hit_count = 0
        self.lives = 5
        self.score = 0
        self.has_key = False
        self.keys_collected = 0
        self.total_keys = 0
        self.collected_keys = set()
        self.wings = 0  # Number of wings (double-jump charges)
        self.has_wings = False      # Tracks if wings are collected
        self.flying = False         # Tracks if currently flying
        self.jump_count = 0         # Already exists
        self.gravity = 1
        self.y_vel = 0
        self.sprite = self.SPRITES["idle_right"][0]
        self.image = self.sprite
        self.mask = pygame.mask.from_surface(self.image)

    def jump(self):
        """Modified jump system with wings"""
        if self.jump_count == 0:
            # Normal jump
            self.y_vel = -self.GRAVITY * 8
            self.jump_count = 1
            self.fall_count = 0
        elif self.jump_count == 1 and self.wings > 0:
            # Double jump only if wings available
            self.y_vel = -self.GRAVITY * 8
            self.jump_count = 2
            self.wings -= 1  # consume one wing
            self.fall_count = 0

    def move(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy

    def move_left(self, vel):
        self.x_vel = -vel
        if self.direction != "left":
            self.direction = "left"
            self.animation_count = 0

    def move_right(self, vel):
        self.x_vel = vel
        if self.direction != "right":
            self.direction = "right"
            self.animation_count = 0

    def make_hit(self):
        if not self.hit:
            self.hit = True
            self.lives -= 1
            print(f"Lives left: {self.lives}")

    def loop(self, fps):
        self.y_vel += min(1, (self.fall_count / fps) * self.GRAVITY)
        self.move(self.x_vel, self.y_vel)

        # 1-second cooldown after hit
        if self.hit:
            self.hit_count += 1
            if self.hit_count > fps * 1:
                self.hit = False
                self.hit_count = 0

        self.fall_count += 1
        self.update_sprite()

    def landed(self):
        self.fall_count = 0
        self.y_vel = 0
        self.jump_count = 0

    def hit_head(self):
        self.y_vel *= -1

    def update_sprite(self):
        sprite_sheet = "idle"
        if self.hit:
            sprite_sheet = "hit"
        elif self.y_vel < 0:
            if self.jump_count == 1:
                sprite_sheet = "jump"
            elif self.jump_count == 2:
                sprite_sheet = "double_jump"
        elif self.y_vel > self.GRAVITY * 2:
            sprite_sheet = "fall"
        elif self.x_vel != 0:
            sprite_sheet = "run"

        sprite_sheet_name = sprite_sheet + "_" + self.direction
        sprites = self.SPRITES[sprite_sheet_name]
        sprite_index = (self.animation_count // self.ANIMATION_DELAY) % len(sprites)
        self.sprite = sprites[sprite_index]

        if sprite_sheet == "run":
            angle = -8 if self.direction == "right" else 8
            self.sprite = pygame.transform.rotate(self.sprite, angle)

        self.animation_count += 1
        self.update()

    def update(self):
        self.rect = self.sprite.get_rect(topleft=(self.rect.x, self.rect.y))
        self.image = self.sprite
        self.mask = pygame.mask.from_surface(self.image)

    def draw(self, win, offset_x):
        win.blit(self.sprite, (self.rect.x - offset_x, self.rect.y))


class Object(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, name=None):
        super().__init__()
        self.rect = pygame.Rect(x, y, width, height)
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.width, self.height, self.name = width, height, name
        self.solid = False  # pickups are not solid by default

    def draw(self, win, offset_x):
        win.blit(self.image, (self.rect.x - offset_x, self.rect.y))

class Block(Object):
    def __init__(self, x, y, size):
        super().__init__(x, y, size, size, "block")
        self.image.blit(get_block(size), (0, 0))
        self.mask = pygame.mask.from_surface(self.image)
        self.solid = True  # Blocks are solid platforms


class Fire(Object):
    ANIMATION_DELAY = 3

    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height, "fire")
        self.fire = load_sprite_sheets("Traps", "Fire", width, height)
        self.image = self.fire["off"][0]
        self.mask = pygame.mask.from_surface(self.image)
        self.animation_count = 0
        self.animation_name = "off"

    def on(self):
        self.animation_name = "on"

    def off(self):
        self.animation_name = "off"

    def loop(self):
        sprites = self.fire[self.animation_name]
        sprite_index = (self.animation_count // self.ANIMATION_DELAY) % len(sprites)
        self.image = sprites[sprite_index]
        self.animation_count += 1
        self.rect = self.image.get_rect(topleft=(self.rect.x, self.rect.y))
        self.mask = pygame.mask.from_surface(self.image)
        if self.animation_count // self.ANIMATION_DELAY > len(sprites):
            self.animation_count = 0


class Enemy(Object):
    def __init__(self, x, y):
        super().__init__(x, y, 100, 100, "enemy")

        # ✅ Use enemy1.png instead of run.png
        self.image = pygame.transform.scale(
            pygame.image.load(join("assets", "enemy", "enemy1.png")).convert_alpha(), (100, 100)
        )

        self.mask = pygame.mask.from_surface(self.image)
        self.is_alive = True
        self.direction = 1  # 1 = right, -1 = left
        self.speed = 2
        self.health = 3
        self.key_dropped = False

    def loop(self):
        if not self.is_alive:
            return
        self.rect.x += self.speed * self.direction

        # Randomly change direction (wandering)
        if random.randint(0, 100) < 2:
            self.direction *= -1

    def take_damage(self):
        if not self.is_alive:
            return False
        self.health -= 1
        if self.health <= 0:
            self.is_alive = False
            return True
        return False


class Key(Object):
    def __init__(self, x, y):
        super().__init__(x, y, 30, 30, "keys")
        self.original_image = pygame.transform.scale(pygame.image.load(join("assets", "keys", "keys.png")).convert_alpha(), (30, 30))
        self.image = self.original_image.copy()
        self.mask = pygame.mask.from_surface(self.image)
        self.base_y = y
        self.float_time = 0
        self.angle = 0

    def loop(self):
        self.float_time += 0.05
        float_offset = math.sin(self.float_time) * 5
        self.rect.y = self.base_y + int(float_offset)
        self.angle = (self.angle + 2) % 360
        rotated_image = pygame.transform.rotate(self.original_image, self.angle)
        self.image = rotated_image
        self.rect = self.image.get_rect(center=(self.rect.centerx, self.rect.centery))
        self.mask = pygame.mask.from_surface(self.image)


class TreasureChest(Object):
    def __init__(self, x, y):
        super().__init__(x, y, 64, 64, "chest")
        chest_folder = os.path.join("assets", "Chest")

        self.closed_img = pygame.transform.scale(
            pygame.image.load(join(chest_folder, "Closed.png")).convert_alpha(), (64, 64)
        )
        self.open_img = pygame.transform.scale(
            pygame.image.load(join(chest_folder, "Open.png")).convert_alpha(), (64, 64)
        )

        self.image = self.closed_img
        self.is_open = False
        self.mask = pygame.mask.from_surface(self.image)

    def open(self):
        self.image = self.open_img
        self.is_open = True


class Projectile(Object):
    def __init__(self, x, y, direction):
        super().__init__(x, y, 10, 5, "bullet")
        self.image.fill((255, 255, 0))
        self.direction = direction
        self.speed = 10
        self.mask = pygame.mask.from_surface(self.image)

    def loop(self):
        self.rect.x += self.speed * self.direction


class DoubleJumpCollectable(Object):
    def __init__(self, x, y):
        super().__init__(x, y, 40, 40, "double_jump")
        self.original_image = pygame.transform.scale(
            pygame.image.load(join("assets", "Collectables", "wings.png")).convert_alpha(), (40, 40)
        )
        self.image = self.original_image.copy()
        self.mask = pygame.mask.from_surface(self.image)
        self.base_y = y
        self.float_time = 0
        self.angle = 0

    def loop(self):
        self.float_time += 0.05
        float_offset = math.sin(self.float_time) * 5
        self.rect.y = self.base_y + int(float_offset)
        self.angle = (self.angle + 2) % 360
        rotated_image = pygame.transform.rotate(self.original_image, self.angle)
        self.image = rotated_image
        self.rect = self.image.get_rect(center=(self.rect.centerx, self.rect.centery))
        self.mask = pygame.mask.from_surface(self.image)

class Portal(Object):
    def __init__(self, x, y):
        super().__init__(x, y, 64, 96, "portal")
        self.image = pygame.transform.scale(
            pygame.image.load(join("assets", "Portal", "portal.png")).convert_alpha(), (64, 96)
        )
        self.mask = pygame.mask.from_surface(self.image)
        self.active = False  # Only visible when level completed

    def draw(self, win, offset_x):
        if self.active:
            super().draw(win, offset_x)

# ---------------- COLLISIONS ----------------
def handle_vertical_collision(player, objects, dy):
    """
    Only solid objects should stop vertical movement and cause 'landed' or 'hit_head'.
    Non-solid objects (keys, wings, chest, enemies, bullets) will be returned as collided
    but won't be treated as platforms.
    """
    collided_objects = []
    for obj in objects:
        if pygame.sprite.collide_mask(player, obj):
            # If the object is solid, apply platform behavior
            if getattr(obj, "solid", False):
                if dy > 0:
                    player.rect.bottom = obj.rect.top
                    player.landed()
                elif dy < 0:
                    player.rect.top = obj.rect.bottom
                    player.hit_head()
            # Always report the object so pickups, fire, enemies can be processed
            collided_objects.append(obj)
    return collided_objects


def collide(player, objects, dx):
    """
    Horizontal collision check should also ignore non-solid objects (so keys/wings
    don't block left/right movement). Return a solid object if collided, otherwise None.
    """
    player.move(dx, 0)
    player.update()
    collided_object = None
    for obj in objects:
        if not getattr(obj, "solid", False):
            continue  # ignore non-solid objects for lateral collisions
        if pygame.sprite.collide_mask(player, obj):
            collided_object = obj
            break
    player.move(-dx, 0)
    player.update()
    return collided_object


def handle_move(player, objects):
    keys = pygame.key.get_pressed()
    player.x_vel = 0
    collide_left = collide(player, objects, -PLAYER_VEL * 2)
    collide_right = collide(player, objects, PLAYER_VEL * 2)

    if keys[pygame.K_LEFT] and not collide_left:
        player.move_left(PLAYER_VEL)
    if keys[pygame.K_RIGHT] and not collide_right:
        player.move_right(PLAYER_VEL)
    

    vertical_collide = handle_vertical_collision(player, objects, player.y_vel)
    to_check = [collide_left, collide_right, *vertical_collide]

    # handle collisions / pickups
    for obj in to_check:
        if not obj:
            continue
        if obj.name == "fire":
            player.make_hit()
        elif obj.name == "keys":
            if obj not in player.collected_keys:
                key_collect_sound.play()
                player.collected_keys.add(obj)
                player.keys_collected += 1
                player.score = player.keys_collected
                if obj in objects:
                    objects.remove(obj)
        elif obj.name == "double_jump":
            # collect wings (double jump charge)
            player.wings += 1
            if obj in objects:
                objects.remove(obj)
        elif obj.name == "chest":
            # NOTE: do NOT open the chest automatically here.
            # Opening must be done via player pressing E so we can trigger level completion consistently.
            pass


# ---------------- DRAW ----------------
def draw(window, background, bg_image, player, objects, bullets, offset_x):
    for tile in background:
        window.blit(bg_image, tile)

    for obj in objects:
        obj.draw(window, offset_x)

    for bullet in bullets:
        bullet.draw(window, offset_x)

    player.draw(window, offset_x)


# ---------------- MAIN & LEVELS ----------------
def main(window, show_intro=True):
    while True:
        if show_intro:
            welcome_screen(window)
            storyline_screen(window)
            instructions_screen(window)
            show_intro = False

        clock = pygame.time.Clock()
        background, bg_image = get_background("treasure_scene.png")
        block_size = 96
        scroll_area_width = 500
        offset_x = 0

        # Load heart image
        heart_img = pygame.image.load("assets/Heart/heart.png").convert_alpha()
        heart_img = pygame.transform.scale(heart_img, (32, 32))

        # Player setup
        player = Player(100, 100, 50, 50)
        player.keys_collected = 0
        player.total_keys = 10
        player.lives = 5
        player.score = 0
        player.has_key = False

        # Fires
        fire_positions = [400, 500, 600, 700, 800, 900, 1100, 1300, 1400, 1500, 1600, 1700, 1800, 1900, 2000, 2100, 2200, 2300, 2400]
        fires = [Fire(x, HEIGHT - block_size - 64, 16, 32) for x in fire_positions]
        for fire in fires:
            fire.on()

        # Floor
        floor = [Block(i * block_size, HEIGHT - block_size, block_size)
                 for i in range(-WIDTH // block_size, (WIDTH * 3) // block_size)]

        # Platforms / Blocks
        stacked_blocks1 = [Block(100, HEIGHT - block_size * i, block_size) for i in range(2, 0, -1)]
        stacked_blocks2 = [Block(200, HEIGHT - block_size * i, block_size) for i in range(1, 4)]
        left_cliff_blocks1 = [Block(300, HEIGHT - block_size * i, block_size) for i in range(2, 5)]
        floating_block1 = Block(400, HEIGHT - block_size * 5, block_size)
        floating_block2 = Block(600, HEIGHT - block_size * 5, block_size)
        stacked_blocks3 = [Block(1000, HEIGHT - block_size * i, block_size) for i in range(5, 0, -1)]
        tree_block1 = Block(1100, HEIGHT - block_size * 6, 96)
        stacked_blocks4 = [Block(1400, HEIGHT - block_size * i, block_size) for i in range(1, 4)]
        floating_block3 = Block(1600, HEIGHT - block_size * 5, block_size)
        stacked_blocks6 = [Block(1700, HEIGHT - block_size * i, block_size) for i in range(2, 0, -1)]
        floating_block4 = Block(1900, HEIGHT - block_size * 5, block_size)
        floating_block5 = Block(2000, HEIGHT - block_size * 5, block_size)
        stacked_blocks7 = [Block(2100, HEIGHT - block_size * i, block_size) for i in range(2, 0, -1)]
        floating_block6 = Block(2000, HEIGHT - block_size * 5, block_size)

        # Keys and wings
        keys = [
            Key(130, HEIGHT - block_size * 6),
            Key(230, HEIGHT - block_size * 6),
            Key(430, HEIGHT - block_size * 6),
            Key(530, HEIGHT - block_size * 6),
            Key(630, HEIGHT - block_size * 6),
            Key(730, HEIGHT - block_size * 6),
            Key(1030, HEIGHT - block_size * 6),
            Key(1230, HEIGHT - block_size * 6),
            Key(2530, HEIGHT - block_size * 3),
        ]
        wings = [
            DoubleJumpCollectable(450, HEIGHT - block_size * 6),
            DoubleJumpCollectable(1000, HEIGHT - block_size * 6)
        ]

        # Enemy and chest
        enemy1 = Enemy(2100, HEIGHT - block_size - 50)
        chest = TreasureChest(2700, HEIGHT - block_size - 60)

        # All game objects
        objects = [
            *floor,
            *fires,
            *stacked_blocks1,
            *stacked_blocks2,
            *stacked_blocks3,
            *stacked_blocks4,
            *stacked_blocks6,
            *stacked_blocks7,
            *left_cliff_blocks1,
            floating_block1,
            floating_block2,
            floating_block3,
            floating_block4,
            floating_block5,
            tree_block1,
            floating_block6,
            *keys,
            *wings,
            enemy1,
            chest
        ]

        bullets = []
        chest_unlock_prompt = False

        # --- Auto Level Complete Flags ---
        level_completed = False

        run = True
        while run:
            clock.tick(FPS)

            # --- Event Handling ---
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    quit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if player.jump_count < 2: 
                           player.jump()    
                    elif player.has_wings and not player.flying:
                        player.y_vel = -15   
                        player.flying = True     
                        player.jump()
                    if event.key == pygame.K_f:
                        direction = 1 if player.direction == "right" else -1
                        bullets.append(Projectile(player.rect.centerx, player.rect.centery, direction))
                    # Chest open logic: only opening via pressing E will mark level complete and transition
                    if event.key == pygame.K_e and chest_unlock_prompt and not chest.is_open:
                        if player.keys_collected >= player.total_keys:
                            chest.open()
                            chest_open_sound.play()
                            level_complete_sound.play()
                            level_completed = True

            # If level completed -> show level complete screen once and proceed to level2
            if level_completed:
                # Wait for player to press any key on the level-complete screen, then go to level2
                level_complete_screen(window, player.score)
                # Pass the player object to level2 so we keep player's lives, wings, etc.
                level2(window, prev_player=player)
                # After level2 returns, we exit the whole game loop (you can modify to go to level3 instead)
                return

            # --- UPDATES ---
            player.loop(FPS)
            for obj in objects:
                if isinstance(obj, (Fire, Enemy, Key, DoubleJumpCollectable)):
                    obj.loop()

            for bullet in bullets[:]:
                bullet.loop()
                if bullet.rect.x < 0 or bullet.rect.x > WIDTH * 3:
                    bullets.remove(bullet)
                    continue
                for obj in objects:
                    if isinstance(obj, Enemy) and obj.is_alive and pygame.sprite.collide_mask(bullet, obj):
                        killed = obj.take_damage()
                        bullets.remove(bullet)
                        if killed and not obj.key_dropped:
                            dropped_key = Key(obj.rect.centerx, obj.rect.top - 40)
                            objects.append(dropped_key)
                            obj.key_dropped = True
                        break

            prev_keys = player.keys_collected
            handle_move(player, objects)
            if player.keys_collected > prev_keys:
                player.score = player.keys_collected
            if player.keys_collected >= player.total_keys:
                player.has_key = True

            # Chest prompt when nearby (opening still happens via E press only)
            chest_unlock_prompt = (
                player.has_key and not chest.is_open and
                player.rect.colliderect(chest.rect.inflate(20, 20))
            )

            # --- Drawing ---
            draw(window, background, bg_image, player, objects, bullets, offset_x)
            draw_hud(window, player, heart_img)

            if chest_unlock_prompt:
                font = pygame.font.SysFont("Arial", 24)
                prompt = font.render("Press E to open chest", True, (255, 255, 0))
                window.blit(prompt, (chest.rect.x - offset_x, chest.rect.y - 40))

            # --- Camera Scroll ---
            if ((player.rect.right - offset_x >= WIDTH - scroll_area_width) and player.x_vel > 0) or \
               ((player.rect.left - offset_x <= scroll_area_width) and player.x_vel < 0):
                offset_x += player.x_vel

            # --- Game Over ---
            if player.lives <= 0:
                game_over_sound.play()
                game_over_screen(window, player.score)
                run = False
                break

            pygame.display.update()



def level2(window, prev_player=None):
    # --- Setup ---
    clock = pygame.time.Clock()
    background, bg_image = get_background("Background.png")
    block_size = 96
    scroll_area_width = 500
    offset_x = 0
    heart_img = pygame.transform.scale(pygame.image.load("assets/Heart/heart.png").convert_alpha(), (32, 32))

    # Player setup
    if prev_player:
        player = prev_player
        player.rect.topleft = (100, 100)
        player.keys_collected = 0
        player.total_keys = 9  # 8 placed + 1 from enemy
        player.has_key = False
        player.score = 0
    else:
        player = Player(100, 100, 50, 50)
        player.total_keys = 9

    # Objects
    fire_positions = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900,2000, 2100, 2200, 2300, 2400,]
    fires = [Fire(x, HEIGHT - block_size - 64, 16, 32) for x in fire_positions]
    for fire in fires: fire.on()
    

    floor = [Block(i * block_size, HEIGHT - block_size, block_size)
             for i in range(-WIDTH // block_size, (WIDTH * 3) // block_size)]
    
    # --- Floating blocks (same style as Level 1) ---
    floating_blocks = [
        Block(100, HEIGHT - block_size * 3, block_size), 
        Block(200, HEIGHT - block_size * 3, block_size),  # floating platform
        Block(300, HEIGHT - block_size * 4, block_size),
        Block(400, HEIGHT - block_size * 4, block_size),
        Block(700, HEIGHT - block_size * 5, block_size),
        Block(800, HEIGHT - block_size * 5, block_size),
        Block(900, HEIGHT - block_size * 5, block_size),
        Block(1000, HEIGHT - block_size * 6, block_size),
        Block(1100, HEIGHT - block_size * 6, block_size),
        Block(1300, HEIGHT - block_size * 5, block_size),
        Block(1300, HEIGHT - block_size * 6, block_size),
        Block(1500, HEIGHT - block_size * 6, block_size),
        Block(2000, HEIGHT - block_size * 7, block_size),
        Block(2000, HEIGHT - block_size * 7, block_size),
        Block(2100, HEIGHT - block_size * 2, block_size),
        Block(2100, HEIGHT - block_size * 3, block_size),
        Block(2100, HEIGHT - block_size * 4, block_size),
        Block(2200, HEIGHT - block_size * 3, block_size),
        Block(2200, HEIGHT - block_size * 4, block_size),
        Block(2200, HEIGHT - block_size * 5, block_size),
    ]  

    
    keys = [
        Key(130, HEIGHT - block_size * 4),
        Key(230, HEIGHT - block_size * 5),
        Key(330, HEIGHT - block_size * 5),
        Key(530, HEIGHT - block_size * 8),
        Key(830, HEIGHT - block_size * 6),
        Key(1030, HEIGHT - block_size * 7),
        Key(2130, HEIGHT - block_size * 5),
        Key(2330, HEIGHT - block_size * 5),
    ]

    wings = [
        DoubleJumpCollectable(600, HEIGHT - block_size * 6),
        DoubleJumpCollectable(800, HEIGHT - block_size * 6),
        DoubleJumpCollectable(900, HEIGHT - block_size * 8),
        DoubleJumpCollectable(1100, HEIGHT - block_size * 7),
    ]

    enemy1 = Enemy(2500, HEIGHT - block_size - 50)
    chest = TreasureChest(2600, HEIGHT - block_size - 15)

    objects = [*floor, *floating_blocks, *fires, *keys, *wings, enemy1, chest]

    bullets = []
    chest_unlock_prompt = False
    level_completed = False
    run = True

    while run:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and player.jump_count < 2:
                    player.jump()
                if event.key == pygame.K_f:
                    direction = 1 if player.direction == "right" else -1
                    bullets.append(Projectile(player.rect.centerx, player.rect.centery, direction))
                if event.key == pygame.K_e and chest_unlock_prompt and not chest.is_open:
                    if player.keys_collected >= player.total_keys:
                        chest.open()
                        chest_open_sound.play()
                        level_complete_sound.play()
                        level_completed = True

        # If this level was completed, show the level complete screen and then end the game (or proceed further)
        if level_completed:
            level_complete_screen(window, player.score)
            # For now: after level 2 completion we just show a final message and quit.
            bg = get_scaled_background("treasure_scene.png")
            window.blit(bg, (0, 0))
            draw_text_with_outline(window, "YOU BEAT THE GAME!", TITLE_FONT, (WIDTH // 2 - 350, HEIGHT // 2 - 80), GREEN, WHITE, 6)
            draw_text_with_outline(window, f"Final Score: {player.score}", MAIN_FONT, (WIDTH // 2 - 120, HEIGHT // 2 + 40), WHITE, BLACK, 3)
            pygame.display.update()
            pygame.time.delay(1500)
            pygame.quit()
            quit()

        player.loop(FPS)
        for obj in objects:
            if isinstance(obj, (Fire, Enemy, Key, DoubleJumpCollectable)):
                obj.loop()

        for bullet in bullets[:]:
            bullet.loop()
            if bullet.rect.x < 0 or bullet.rect.x > WIDTH * 3:
                bullets.remove(bullet)
                continue
            for obj in objects:
                if isinstance(obj, Enemy) and obj.is_alive and pygame.sprite.collide_mask(bullet, obj):
                    killed = obj.take_damage()
                    bullets.remove(bullet)
                    if killed and not obj.key_dropped:
                        dropped_key = Key(obj.rect.centerx, obj.rect.top - 40)
                        objects.append(dropped_key)
                        obj.key_dropped = True
                    break

        prev = player.keys_collected
        handle_move(player, objects)
        if player.keys_collected > prev:
            player.score = player.keys_collected
        if player.keys_collected >= player.total_keys:
            player.has_key = True

        chest_unlock_prompt = player.has_key and not chest.is_open and player.rect.colliderect(chest.rect.inflate(20, 20))

        draw(window, background, bg_image, player, objects, bullets, offset_x)
        draw_hud(window, player, heart_img)

        if chest_unlock_prompt:
            draw_text_with_outline(window, "Press E to open the chest", MAIN_FONT,
                                   (WIDTH // 2 - 200, HEIGHT - 60), WHITE, BLACK, 3)

        # Scrolling
        if ((player.rect.right - offset_x >= WIDTH - scroll_area_width) and player.x_vel > 0) or \
           ((player.rect.left - offset_x <= scroll_area_width) and player.x_vel < 0):
            offset_x += player.x_vel

        if player.lives <= 0:
            game_over_sound.play()
            game_over_screen(window, player.score)
            run = False
            break 

        pygame.display.update()

def level3(window, prev_player=None):
    clock = pygame.time.Clock()
    background, bg_image = get_background("desert_background.png")
    block_size = 96
    scroll_area_width = 500
    offset_x = 0
    heart_img = pygame.transform.scale(pygame.image.load("assets/Heart/heart.png").convert_alpha(), (32, 32))

    # Player setup
    if prev_player:
        player = prev_player
        player.rect.topleft = (100, 100)
        player.keys_collected = 0
        player.total_keys = 12
        player.has_key = False
        player.score = 0
    else:
        player = Player(100, 100, 50, 50)
        player.total_keys = 12

    # Example fire/platforms
    fires = [Fire(x, HEIGHT - block_size - 64, 16, 32) for x in [400, 800, 1200, 1500, 2000]]
    for fire in fires: fire.on()
    floor = [Block(i * block_size, HEIGHT - block_size, block_size)
             for i in range(-WIDTH // block_size, (WIDTH * 3) // block_size)]

    # Keys, wings, enemy, chest
    keys = [Key(300, HEIGHT - block_size * 6), Key(700, HEIGHT - block_size * 5),
            Key(1100, HEIGHT - block_size * 4), Key(1600, HEIGHT - block_size * 5)]
    wings = [DoubleJumpCollectable(500, HEIGHT - block_size * 6)]
    enemy1 = Enemy(1800, HEIGHT - block_size - 50)
    chest = TreasureChest(2500, HEIGHT - block_size - 60)

    objects = [*floor, *fires, *keys, *wings, enemy1, chest]
    bullets = []
    chest_unlock_prompt = False
    level_completed = False

    run = True
    while run:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and player.jump_count < 2:
                    player.jump()
                if event.key == pygame.K_f:
                    direction = 1 if player.direction == "right" else -1
                    bullets.append(Projectile(player.rect.centerx, player.rect.centery, direction))
                if event.key == pygame.K_e and chest_unlock_prompt and not chest.is_open:
                    if player.keys_collected >= player.total_keys:
                        chest.open()
                        chest_open_sound.play()
                        level_complete_sound.play()
                        level_completed = True

        if level_completed:
            level_complete_screen(window, player.score)
            level4(window, prev_player=player)  # go to level 4
            return

        # Update
        player.loop(FPS)
        for obj in objects:
            if isinstance(obj, (Fire, Enemy, Key, DoubleJumpCollectable)):
                obj.loop()
        for bullet in bullets[:]:
            bullet.loop()
            if bullet.rect.x < 0 or bullet.rect.x > WIDTH * 3:
                bullets.remove(bullet); continue
            for obj in objects:
                if isinstance(obj, Enemy) and obj.is_alive and pygame.sprite.collide_mask(bullet, obj):
                    killed = obj.take_damage()
                    bullets.remove(bullet)
                    if killed and not obj.key_dropped:
                        objects.append(Key(obj.rect.centerx, obj.rect.top - 40))
                        obj.key_dropped = True
                    break

        prev_keys = player.keys_collected
        handle_move(player, objects)
        if player.keys_collected > prev_keys:
            player.score = player.keys_collected
        if player.keys_collected >= player.total_keys:
            player.has_key = True

        chest_unlock_prompt = (
            player.has_key and not chest.is_open and
            player.rect.colliderect(chest.rect.inflate(20, 20))
        )

        draw(window, background, bg_image, player, objects, bullets, offset_x)
        draw_hud(window, player, heart_img)

        if chest_unlock_prompt:
            font = pygame.font.SysFont("Arial", 24)
            window.blit(font.render("Press E to open chest", True, (255, 255, 0)),
                        (chest.rect.x - offset_x, chest.rect.y - 40))

        # Camera scroll
        if ((player.rect.right - offset_x >= WIDTH - scroll_area_width) and player.x_vel > 0) or \
           ((player.rect.left - offset_x <= scroll_area_width) and player.x_vel < 0):
            offset_x += player.x_vel

        if player.lives <= 0:
            game_over_sound.play()
            game_over_screen(window, player.score)
            run = False
            break
        pygame.display.update()


def level4(window, prev_player=None):
    clock = pygame.time.Clock()
    background, bg_image = get_background("desert_background.png")
    block_size = 96
    scroll_area_width = 500
    offset_x = 0
    heart_img = pygame.transform.scale(pygame.image.load("assets/Heart/heart.png").convert_alpha(), (32, 32))

    # Player setup
    if prev_player:
        player = prev_player
        player.rect.topleft = (100, 100)
        player.keys_collected = 0
        player.total_keys = 14
        player.has_key = False
        player.score = 0
    else:
        player = Player(100, 100, 50, 50)
        player.total_keys = 14

    # Fires
    fire_positions = [400, 800, 1200, 1600, 2000, 2400]
    fires = [Fire(x, HEIGHT - block_size - 64, 16, 32) for x in fire_positions]
    for fire in fires: fire.on()

    # Floor
    floor = [Block(i * block_size, HEIGHT - block_size, block_size) for i in range(-WIDTH // block_size, (WIDTH * 3) // block_size)]

    # Platforms
    floating_blocks = [
        Block(200, HEIGHT - block_size * 4, block_size),
        Block(500, HEIGHT - block_size * 5, block_size),
        Block(900, HEIGHT - block_size * 6, block_size),
        Block(1400, HEIGHT - block_size * 5, block_size),
        Block(1700, HEIGHT - block_size * 4, block_size),
        Block(2100, HEIGHT - block_size * 6, block_size),
        Block(2300, HEIGHT - block_size * 5, block_size),
    ]

    # Keys
    keys = [
        Key(220, HEIGHT - block_size * 5),
        Key(520, HEIGHT - block_size * 6),
        Key(920, HEIGHT - block_size * 7),
        Key(1420, HEIGHT - block_size * 6),
        Key(1720, HEIGHT - block_size * 5),
        Key(2120, HEIGHT - block_size * 7),
        Key(2320, HEIGHT - block_size * 6),
        Key(2500, HEIGHT - block_size * 5),
    ]

    # Wings
    wings = [
        DoubleJumpCollectable(600, HEIGHT - block_size * 6),
        DoubleJumpCollectable(1500, HEIGHT - block_size * 6),
    ]

    # Enemies
    enemies = [
        Enemy(1800, HEIGHT - block_size - 50),
        Enemy(2000, HEIGHT - block_size - 50),
        Enemy(2200, HEIGHT - block_size - 50),
    ]

    # Chest
    chest = TreasureChest(2600, HEIGHT - block_size - 60)

    objects = [*floor, *floating_blocks, *fires, *keys, *wings, *enemies, chest]
    bullets = []
    chest_unlock_prompt = False
    level_completed = False

    run = True
    while run:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and player.jump_count < 2:
                    player.jump()
                if event.key == pygame.K_f:
                    direction = 1 if player.direction == "right" else -1
                    bullets.append(Projectile(player.rect.centerx, player.rect.centery, direction))
                if event.key == pygame.K_e and chest_unlock_prompt and not chest.is_open:
                    if player.keys_collected >= player.total_keys:
                        chest.open()
                        chest_open_sound.play()
                        level_complete_sound.play()
                        level_completed = True

        if level_completed:
            level_complete_screen(window, player.score)
            level5(window, prev_player=player)
            return

        # Updates
        player.loop(FPS)
        for obj in objects:
            if isinstance(obj, (Fire, Enemy, Key, DoubleJumpCollectable)):
                obj.loop()
        for bullet in bullets[:]:
            bullet.loop()
            if bullet.rect.x < 0 or bullet.rect.x > WIDTH * 3:
                bullets.remove(bullet)
                continue
            for obj in objects:
                if isinstance(obj, Enemy) and obj.is_alive and pygame.sprite.collide_mask(bullet, obj):
                    killed = obj.take_damage()
                    bullets.remove(bullet)
                    if killed and not obj.key_dropped:
                        objects.append(Key(obj.rect.centerx, obj.rect.top - 40))
                        obj.key_dropped = True
                    break

        prev_keys = player.keys_collected
        handle_move(player, objects)
        if player.keys_collected > prev_keys:
            player.score = player.keys_collected
        if player.keys_collected >= player.total_keys:
            player.has_key = True

        chest_unlock_prompt = (
            player.has_key and not chest.is_open and
            player.rect.colliderect(chest.rect.inflate(20, 20))
        )

        draw(window, background, bg_image, player, objects, bullets, offset_x)
        draw_hud(window, player, heart_img)

        if chest_unlock_prompt:
            draw_text_with_outline(window, "Press E to open the chest", MAIN_FONT,
                                   (chest.rect.x - offset_x, chest.rect.y - 40), WHITE, BLACK, 3)

        # Camera scroll
        if ((player.rect.right - offset_x >= WIDTH - scroll_area_width) and player.x_vel > 0) or \
           ((player.rect.left - offset_x <= scroll_area_width) and player.x_vel < 0):
            offset_x += player.x_vel

        if player.lives <= 0:
            game_over_sound.play()
            game_over_screen(window, player.score)
            run = False
            break

        pygame.display.update()


def level5(window, prev_player=None):
    clock = pygame.time.Clock()
    background, bg_image = get_background("treasure_scene.png")
    block_size = 96
    scroll_area_width = 500
    offset_x = 0
    heart_img = pygame.transform.scale(pygame.image.load("assets/Heart/heart.png").convert_alpha(), (32, 32))

    # Player setup
    if prev_player:
        player = prev_player
        player.rect.topleft = (100, 100)
        player.keys_collected = 0
        player.total_keys = 16
        player.has_key = False
        player.score = 0
    else:
        player = Player(100, 100, 50, 50)
        player.total_keys = 16

    # Fires
    fire_positions = [300, 600, 900, 1200, 1500, 1800, 2100, 2400]
    fires = [Fire(x, HEIGHT - block_size - 64, 16, 32) for x in fire_positions]
    for fire in fires: fire.on()

    # Floor
    floor = [Block(i * block_size, HEIGHT - block_size, block_size) for i in range(-WIDTH // block_size, (WIDTH * 3) // block_size)]

    # Platforms
    floating_blocks = [
        Block(250, HEIGHT - block_size * 5, block_size),
        Block(550, HEIGHT - block_size * 6, block_size),
        Block(850, HEIGHT - block_size * 5, block_size),
        Block(1150, HEIGHT - block_size * 6, block_size),
        Block(1450, HEIGHT - block_size * 5, block_size),
        Block(1750, HEIGHT - block_size * 6, block_size),
        Block(2050, HEIGHT - block_size * 5, block_size),
    ]

    # Keys
    keys = [
        Key(270, HEIGHT - block_size * 6),
        Key(570, HEIGHT - block_size * 7),
        Key(870, HEIGHT - block_size * 6),
        Key(1170, HEIGHT - block_size * 7),
        Key(1470, HEIGHT - block_size * 6),
        Key(1770, HEIGHT - block_size * 7),
        Key(2070, HEIGHT - block_size * 6),
        Key(2370, HEIGHT - block_size * 5),
    ]

    # Wings
    wings = [
        DoubleJumpCollectable(650, HEIGHT - block_size * 6),
        DoubleJumpCollectable(1450, HEIGHT - block_size * 6),
    ]

    # Enemies
    enemies = [
        Enemy(1600, HEIGHT - block_size - 50),
        Enemy(1900, HEIGHT - block_size - 50),
        Enemy(2200, HEIGHT - block_size - 50),
    ]

    # Chest
    chest = TreasureChest(2600, HEIGHT - block_size - 60)

    objects = [*floor, *floating_blocks, *fires, *keys, *wings, *enemies, chest]
    bullets = []
    chest_unlock_prompt = False
    level_completed = False

    run = True
    while run:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and player.jump_count < 2:
                    player.jump()
                if event.key == pygame.K_f:
                    direction = 1 if player.direction == "right" else -1
                    bullets.append(Projectile(player.rect.centerx, player.rect.centery, direction))
                if event.key == pygame.K_e and chest_unlock_prompt and not chest.is_open:
                    if player.keys_collected >= player.total_keys:
                        chest.open()
                        chest_open_sound.play()
                        level_complete_sound.play()
                        level_completed = True

        if level_completed:
            # Final "You Won" screen
            bg = get_scaled_background("treasure_scene.png")
            window.blit(bg, (0, 0))
            draw_text_with_outline(window, "CONGRATULATIONS!", TITLE_FONT, (WIDTH // 2 - 350, HEIGHT // 2 - 100), GREEN, WHITE, 6)
            draw_text_with_outline(window, f"Final Score: {player.score}", MAIN_FONT, (WIDTH // 2 - 120, HEIGHT // 2 + 40), WHITE, BLACK, 3)
            pygame.display.update()
            pygame.time.delay(2500)
            pygame.quit()
            quit()

        # Updates
        player.loop(FPS)
        for obj in objects:
            if isinstance(obj, (Fire, Enemy, Key, DoubleJumpCollectable)):
                obj.loop()
        for bullet in bullets[:]:
            bullet.loop()
            if bullet.rect.x < 0 or bullet.rect.x > WIDTH * 3:
                bullets.remove(bullet)
                continue
            for obj in objects:
                if isinstance(obj, Enemy) and obj.is_alive and pygame.sprite.collide_mask(bullet, obj):
                    killed = obj.take_damage()
                    bullets.remove(bullet)
                    if killed and not obj.key_dropped:
                        objects.append(Key(obj.rect.centerx, obj.rect.top - 40))
                        obj.key_dropped = True
                    break

        prev_keys = player.keys_collected
        handle_move(player, objects)
        if player.keys_collected > prev_keys:
            player.score = player.keys_collected
        if player.keys_collected >= player.total_keys:
            player.has_key = True

        chest_unlock_prompt = (
            player.has_key and not chest.is_open and
            player.rect.colliderect(chest.rect.inflate(20, 20))
        )

        draw(window, background, bg_image, player, objects, bullets, offset_x)
        draw_hud(window, player, heart_img)

        if chest_unlock_prompt:
            draw_text_with_outline(window, "Press E to open the chest", MAIN_FONT,
                                   (chest.rect.x - offset_x, chest.rect.y - 40), WHITE, BLACK, 3)

        # Camera scroll
        if ((player.rect.right - offset_x >= WIDTH - scroll_area_width) and player.x_vel > 0) or \
           ((player.rect.left - offset_x <= scroll_area_width) and player.x_vel < 0):
            offset_x += player.x_vel

        if player.lives <= 0:
            game_over_sound.play()
            game_over_screen(window, player.score)
            run = False
            break

        pygame.display.update()


    pygame.quit()
    quit()



if __name__ == "__main__":
    main(window, show_intro=True)
