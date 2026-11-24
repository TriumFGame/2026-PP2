from datetime import datetime
from pathlib import Path
import math
import pygame


class MickeyClock:
    def __init__(
        self,
        width: int = 600,
        height: int = 600,
        dial_image_path: Path | None = None,
        left_hand_path: Path | None = None,
        right_hand_path: Path | None = None,
    ) -> None:
        self.width = width
        self.height = height
        self.center = (width // 2, height // 2)
        self.radius = min(width, height) // 2 - 30

        self.bg_color = (245, 246, 248)
        self.dial_bg = (255, 250, 224)
        self.border_color = (30, 30, 30)
        self.text_bg_color = (255, 255, 255)
        self.text_color = (20, 20, 20)

        self.dial_surface = self._build_dial(dial_image_path)
        self.left_hand = self._prepare_hand(left_hand_path, target_length=155, base_angle=-42, base_offset=(0.20, 0.88))
        self.right_hand = self._prepare_hand(right_hand_path, target_length=195, base_angle=42, base_offset=(0.80, 0.88))

    def _build_dial(self, image_path: Path | None) -> pygame.Surface:
        canvas = pygame.Surface((self.width, self.height))
        canvas.fill(self.bg_color)

        if image_path is not None and image_path.exists():
            raw = pygame.image.load(str(image_path)).convert()
            side = min(raw.get_width(), raw.get_height())
            left = (raw.get_width() - side) // 2
            top = (raw.get_height() - side) // 2
            cropped = raw.subsurface(pygame.Rect(left, top, side, side))

            diameter = self.radius * 2
            scaled = pygame.transform.smoothscale(cropped, (diameter, diameter))

            mask = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
            pygame.draw.circle(mask, (255, 255, 255, 255), (self.radius, self.radius), self.radius)
            scaled_alpha = scaled.convert_alpha()
            scaled_alpha.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

            canvas.blit(scaled_alpha, (self.center[0] - self.radius, self.center[1] - self.radius))
        else:
            pygame.draw.circle(canvas, self.dial_bg, self.center, self.radius)
            for mark in range(60):
                angle_rad = math.radians(mark * 6)
                is_major = mark % 5 == 0
                outer_r = self.radius - 8
                inner_r = self.radius - (24 if is_major else 14)
                p1 = (self.center[0] + inner_r * math.sin(angle_rad), self.center[1] - inner_r * math.cos(angle_rad))
                p2 = (self.center[0] + outer_r * math.sin(angle_rad), self.center[1] - outer_r * math.cos(angle_rad))
                pygame.draw.line(canvas, self.border_color, p1, p2, 3 if is_major else 1)

        pygame.draw.circle(canvas, self.border_color, self.center, self.radius, 4)
        return canvas

    def _prepare_hand(
        self,
        path: Path | None,
        target_length: int,
        base_angle: float,
        base_offset: tuple[float, float],
    ) -> pygame.Surface:
        if path is None or not path.exists():
            fallback = pygame.Surface((target_length * 2, target_length * 2), pygame.SRCALPHA)
            pygame.draw.line(fallback, (30, 30, 30), (target_length, target_length), (target_length, 15), 6)
            return fallback

        raw = pygame.image.load(str(path)).convert_alpha()
        bbox = raw.get_bounding_rect(min_alpha=1)
        cropped = raw.subsurface(bbox).copy()

        scale = target_length / max(cropped.get_width(), cropped.get_height())
        new_size = (max(1, int(cropped.get_width() * scale)), max(1, int(cropped.get_height() * scale)))
        scaled = pygame.transform.smoothscale(cropped, new_size)

        w, h = scaled.get_size()
        pivot_x = int(w * base_offset[0])
        pivot_y = int(h * base_offset[1])

        canvas_size = max(w, h) * 3
        centered = pygame.Surface((canvas_size, canvas_size), pygame.SRCALPHA)
        center_pos = canvas_size // 2
        centered.blit(scaled, (center_pos - pivot_x, center_pos - pivot_y))

        return pygame.transform.rotate(centered, base_angle)

    def get_angles(self, now: datetime | None = None) -> tuple[float, float]:
        current = now or datetime.now()
        hours_12 = current.hour % 12
        minutes = current.minute % 60

        hour_angle = -((hours_12 + minutes / 60.0) * 30.0)
        minute_angle = -(minutes * 6.0)
        return hour_angle, minute_angle

    def _draw_hand(self, surface: pygame.Surface, sprite: pygame.Surface, angle: float) -> None:
        rotated = pygame.transform.rotate(sprite, angle)
        rect = rotated.get_rect(center=self.center)
        surface.blit(rotated, rect)

    def _draw_hh_mm(self, surface: pygame.Surface, font: pygame.font.Font, now: datetime) -> None:
        time_text = f"{now.hour:02d}:{now.minute:02d}"
        label = font.render(time_text, True, self.text_color)
        rect = label.get_rect(center=(self.center[0], self.center[1] + int(self.radius * 0.58)))
        box = rect.inflate(24, 10)
        pygame.draw.rect(surface, self.text_bg_color, box, border_radius=8)
        pygame.draw.rect(surface, self.border_color, box, width=2, border_radius=8)
        surface.blit(label, rect)

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        now = datetime.now()
        hour_angle, minute_angle = self.get_angles(now)

        surface.blit(self.dial_surface, (0, 0))
        self._draw_hh_mm(surface, font, now)
        self._draw_hand(surface, self.left_hand, hour_angle)
        self._draw_hand(surface, self.right_hand, minute_angle)
        pygame.draw.circle(surface, self.border_color, self.center, 8)