from pathlib import Path
import pygame
from clock import MickeyClock


def main() -> None:
    pygame.init()
    pygame.font.init()

    width, height = 600, 600
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Mickey's Clock — HH:MM")

    clock_fps = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 32, bold=True)

    practice_root = Path(__file__).resolve().parent.parent
    images_dir = practice_root / "images"

    mickey_clock = MickeyClock(
        width=width,
        height=height,
        dial_image_path=images_dir / "mickeyclock.jpeg",
        left_hand_path=images_dir / "hour_hand_arm.png",
        right_hand_path=images_dir / "minute_hand_arm.png",
    )

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        mickey_clock.draw(screen, font)
        pygame.display.flip()
        clock_fps.tick(10)

    pygame.quit()


if __name__ == "__main__":
    main()