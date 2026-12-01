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
    def __init__(self
