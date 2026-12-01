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

SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
SPEED = 5
COIN_SPEED = 4
SCORE = 0
COINS = 0

font = pygame.font.SysFont("Verdana", 60)
font_small = pygame.font.SysFont("Verdana", 20, bold=True)
game_over = font.render("Game Over", True, BLACK)


def make_road_background():
    surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    surf.fill(GRAY)
    lane_x_positions = [100, 300]
    for lx in lane_x_positions:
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
pygame.display.set_caption("Game")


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

        if self.rect.left > 0:
            if pressed_keys[K_LEFT]:
                self.rect.move_ip(-5, 0)
        if self.rect.right < SCREEN_WIDTH:
            if pressed_keys[K_RIGHT]:
                self.rect.move_ip(5, 0)


class Coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        radius = 14
        self.image = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, GOLD, (radius, radius), radius)
        pygame.draw.circle(self.image, (170, 125, 0), (radius, radius), radius, 2)
        self.rect = self.image.get_rect()
        self.respawn()

    def respawn(self):
        self.rect.center = (random.randint(45, SCREEN_WIDTH - 45), random.randint(-220, -30))

    def move(self):
        self.rect.move_ip(0, COIN_SPEED)
        if self.rect.top > SCREEN_HEIGHT:
            self.respawn()


P1 = Player()
E1 = Enemy()
C1 = Coin()

enemies = pygame.sprite.Group()
enemies.add(E1)

coins_group = pygame.sprite.Group()
coins_group.add(C1)

all_sprites = pygame.sprite.Group()
all_sprites.add(P1)
all_sprites.add(E1)
all_sprites.add(C1)

INC_SPEED = pygame.USEREVENT + 1
pygame.time.set_timer(INC_SPEED, 1000)

while True:
    for event in pygame.event.get():
        if event.type == INC_SPEED:
            SPEED += 0.5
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
        COINS += 1
        C1.respawn()

    coins_text = font_small.render(f"Coins: {COINS}", True, BLACK)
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
