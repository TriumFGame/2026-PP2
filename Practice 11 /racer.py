import random
import sys
import time
import pygame
from pygame.locals import *

pygame.init()

FPS = 60
FramePerSec = pygame.time.Clock()

BLUE = (30, 144, 255)
RED = (220, 40, 40)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (185, 185, 185)
GOLD = (255, 215, 0)
SILVER = (192, 200, 210)
ORANGE = (255, 140, 0)

SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
BASE_SPEED = 5
SPEED = BASE_SPEED
COIN_SPEED = 4
COINS_FOR_SPEEDUP = 5
SPEED_STEP = 1.5
SCORE = 0
COINS = 0
last_speedup_milestone = 0

font = pygame.font.SysFont("Verdana", 60)
font_small = pygame.font.SysFont("Verdana", 18, bold=True)
game_over = font.render("Game Over", True, BLACK)


def make_road_background():
    surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    surf.fill(GRAY)
    for lx in [100, 300]:
        for y in range(0, SCREEN_HEIGHT, 120):
            pygame.draw.rect(surf, WHITE, (lx - 12, y, 24, 70))
    return surf


def make_car_sprite(body_color, glass_color):
    surf = pygame.Surface((54, 100), pygame.SRCALPHA)
    pygame.draw.rect(surf, body_color, (4, 6, 46, 88), border_radius=16)
    pygame.draw.rect(surf, BLACK, (4, 6, 46, 88), 2, border_radius=16)
    pygame.draw.rect(surf, glass_color, (11, 24, 32, 22), border_radius=6)
    pygame.draw.rect(surf, (45, 50, 55), (13, 62, 28, 18), border_radius=5)
    pygame.draw.rect(surf, (255, 220, 80), (8, 8, 9, 6), border_radius=2)
    pygame.draw.rect(surf, (255, 220, 80), (37, 8, 9, 6), border_radius=2)
    return surf


def load_bg(filename):
    try:
        return pygame.image.load(filename).convert()
    except FileNotFoundError:
        return make_road_background()


def load_car(filename, body_color, glass_color):
    try:
        return pygame.image.load(filename).convert_alpha()
    except FileNotFoundError:
        return make_car_sprite(body_color, glass_color)


def load_sound(filename):
    try:
        return pygame.mixer.Sound(filename)
    except (FileNotFoundError, pygame.error):
        return None


background = load_bg("AnimatedStreet.png")
crash_sound = load_sound("crash.wav")

DISPLAYSURF = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
DISPLAYSURF.fill(WHITE)
pygame.display.set_caption("Practice 11 - Racer")


class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = load_car("Enemy.png", RED, (60, 180, 235))
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(60, SCREEN_WIDTH - 60), 0)

    def move(self):
        global SCORE
        self.rect.move_ip(0, SPEED)
        if self.rect.top > SCREEN_HEIGHT:
            SCORE += 1
            self.rect.top = 0
            self.rect.center = (random.randint(60, SCREEN_WIDTH - 60), 0)


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = load_car("Player.png", BLUE, (45, 50, 55))
        self.rect = self.image.get_rect()
        self.rect.center = (140, 500)

    def move(self):
        pressed_keys = pygame.key.get_pressed()
        if self.rect.left > 0 and pressed_keys[K_LEFT]:
            self.rect.move_ip(-5, 0)
        if self.rect.right < SCREEN_WIDTH and pressed_keys[K_RIGHT]:
            self.rect.move_ip(5, 0)


class Coin(pygame.sprite.Sprite):
    COIN_TYPES = [
        (1, 11, SILVER),
        (2, 14, GOLD),
        (5, 17, ORANGE),
    ]

    def __init__(self):
        super().__init__()
        self.weight = 1
        self.rect = pygame.Rect(0, 0, 28, 28)
        self.respawn()

    def _build_image(self, radius, fill_color):
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, fill_color, (radius, radius), radius)
        pygame.draw.circle(surf, BLACK, (radius, radius), radius, 2)
        label = font_small.render(str(self.weight), True, BLACK)
        surf.blit(label, label.get_rect(center=(radius, radius)))
        return surf

    def respawn(self):
        self.weight, radius, fill_color = random.choice(self.COIN_TYPES)
        self.image = self._build_image(radius, fill_color)
        self.rect = self.image.get_rect(
            center=(random.randint(45, SCREEN_WIDTH - 45), random.randint(-220, -30))
        )

    def move(self):
        self.rect.move_ip(0, COIN_SPEED)
        if self.rect.top > SCREEN_HEIGHT:
            self.respawn()


P1 = Player()
E1 = Enemy()
C1 = Coin()

enemies = pygame.sprite.Group(E1)
coins_group = pygame.sprite.Group(C1)
all_sprites = pygame.sprite.Group(P1, E1, C1)

while True:
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

    DISPLAYSURF.blit(background, (0, 0))

    scores = font_small.render(f"Score: {SCORE}", True, BLACK)
    DISPLAYSURF.blit(scores, (10, 10))

    for entity in all_sprites:
        DISPLAYSURF.blit(entity.image, entity.rect)
        entity.move()

    if pygame.sprite.spritecollideany(P1, coins_group):
        COINS += C1.weight
        C1.respawn()

        milestone = COINS // COINS_FOR_SPEEDUP
        if milestone > last_speedup_milestone:
            last_speedup_milestone = milestone
            SPEED = BASE_SPEED + milestone * SPEED_STEP

    coins_text = font_small.render(f"Coins: {COINS} | Spd: {SPEED:.1f}", True, BLACK)
    DISPLAYSURF.blit(coins_text, (SCREEN_WIDTH - coins_text.get_width() - 10, 10))

    if pygame.sprite.spritecollideany(P1, enemies):
        if crash_sound is not None:
            crash_sound.play()
        time.sleep(0.5)

        DISPLAYSURF.fill(RED)
        DISPLAYSURF.blit(game_over, (30, 250))

        pygame.display.update()
        for entity in all_sprites:
            entity.kill()
        time.sleep(2)
        pygame.quit()
        sys.exit()

    pygame.display.update()
    FramePerSec.tick(FPS)
