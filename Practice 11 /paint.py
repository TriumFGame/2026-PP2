import math
import sys
import pygame

pygame.init()

WIDTH, HEIGHT = 1040, 650
TOOLBAR_HEIGHT = 70
CANVAS_TOP = TOOLBAR_HEIGHT
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Practice 11 - Paint")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 14, bold=True)

canvas = pygame.Surface((WIDTH, HEIGHT - CANVAS_TOP))
canvas.fill((255, 255, 255))

COLORS = [
    ("Black", (20, 20, 20)),
    ("Red", (220, 53, 69)),
    ("Green", (40, 167, 69)),
    ("Blue", (0, 123, 255)),
    ("Yellow", (255, 193, 7)),
    ("Purple", (111, 66, 193)),
]

TOOLS = [
    ("brush", "Brush"),
    ("square", "Square"),
    ("right_tri", "Right Tri"),
    ("eq_tri", "Eq Tri"),
    ("rhombus", "Rhombus"),
    ("eraser", "Eraser"),
]


def get_toolbar_layout():
    color_rects = []
    x = 12
    for name, rgb in COLORS:
        rect = pygame.Rect(x, 17, 32, 34)
        color_rects.append((rect, name, rgb))
        x += 38

    tool_rects = []
    tx = x + 16
    for tool_id, label in TOOLS:
        rect = pygame.Rect(tx, 17, 82, 34)
        tool_rects.append((rect, tool_id, label))
        tx += 88

    clear_rect = pygame.Rect(WIDTH - 86, 17, 74, 34)
    return color_rects, tool_rects, clear_rect


def get_shape_points(tool, start_pos, current_pos):
    sx, sy = start_pos[0], start_pos[1] - CANVAS_TOP
    cx, cy = current_pos[0], current_pos[1] - CANVAS_TOP
    dx = cx - sx
    dy = cy - sy

    if tool == "square":
        side = max(abs(dx), abs(dy))
        if side < 2:
            return None
        sign_x = 1 if dx >= 0 else -1
        sign_y = 1 if dy >= 0 else -1
        x2 = sx + sign_x * side
        y2 = sy + sign_y * side
        return [(sx, sy), (x2, sy), (x2, y2), (sx, y2)]

    if tool == "right_tri":
        if abs(dx) < 2 or abs(dy) < 2:
            return None
        return [(sx, sy), (sx, cy), (cx, cy)]

    if tool == "eq_tri":
        side = math.hypot(dx, dy)
        if side < 2:
            return None
        height = side * math.sqrt(3) / 2
        vx = (sx + cx) / 2
        vy = sy - height
        return [(sx, sy), (cx, sy), (vx, vy)]

    if tool == "rhombus":
        if abs(dx) < 2 or abs(dy) < 2:
            return None
        mid_x = (sx + cx) / 2
        mid_y = (sy + cy) / 2
        return [(mid_x, sy), (cx, mid_y), (mid_x, cy), (sx, mid_y)]

    return None


def draw_shape(surface, tool, start_pos, current_pos, color, thickness):
    pts = get_shape_points(tool, start_pos, current_pos)
    if pts is not None:
        pygame.draw.polygon(surface, color, pts, thickness)


def main():
    current_color = COLORS[0][1]
    current_tool = "brush"
    brush_size = 5
    eraser_size = 22
    shape_thickness = 3

    drawing = False
    drag_start = None
    last_pos = None

    color_rects, tool_rects, clear_rect = get_toolbar_layout()

    while True:
        clock.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos

                if my < CANVAS_TOP:
                    for rect, _, rgb in color_rects:
                        if rect.collidepoint(mx, my):
                            current_color = rgb
                            if current_tool == "eraser":
                                current_tool = "brush"

                    for rect, tool_id, _ in tool_rects:
                        if rect.collidepoint(mx, my):
                            current_tool = tool_id

                    if clear_rect.collidepoint(mx, my):
                        canvas.fill((255, 255, 255))
                else:
                    drawing = True
                    drag_start = (mx, my)
                    last_pos = (mx, my - CANVAS_TOP)

                    if current_tool == "brush":
                        pygame.draw.circle(canvas, current_color, last_pos, brush_size // 2)
                    elif current_tool == "eraser":
                        pygame.draw.circle(canvas, (255, 255, 255), last_pos, eraser_size // 2)

            elif event.type == pygame.MOUSEMOTION and drawing:
                mx, my = event.pos
                canvas_pt = (mx, max(0, my - CANVAS_TOP))

                if current_tool == "brush":
                    pygame.draw.line(canvas, current_color, last_pos, canvas_pt, brush_size)
                    pygame.draw.circle(canvas, current_color, canvas_pt, brush_size // 2)
                    last_pos = canvas_pt
                elif current_tool == "eraser":
                    pygame.draw.line(canvas, (255, 255, 255), last_pos, canvas_pt, eraser_size)
                    pygame.draw.circle(canvas, (255, 255, 255), canvas_pt, eraser_size // 2)
                    last_pos = canvas_pt

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
                mx, my = event.pos
                end_pt = (mx, max(CANVAS_TOP, my))

                if current_tool in ("square", "right_tri", "eq_tri", "rhombus") and drag_start is not None:
                    draw_shape(canvas, current_tool, drag_start, end_pt, current_color, shape_thickness)

                drawing = False
                drag_start = None
                last_pos = None

        screen.fill((225, 229, 235))
        pygame.draw.line(screen, (160, 168, 180), (0, CANVAS_TOP - 1), (WIDTH, CANVAS_TOP - 1), 2)

        for rect, _, rgb in color_rects:
            pygame.draw.rect(screen, rgb, rect, border_radius=5)
            border_col = (0, 123, 255) if rgb == current_color and current_tool != "eraser" else (90, 90, 90)
            border_w = 3 if rgb == current_color and current_tool != "eraser" else 1
            pygame.draw.rect(screen, border_col, rect, border_w, border_radius=5)

        for rect, tool_id, label in tool_rects:
            active = tool_id == current_tool
            bg_col = (52, 58, 64) if active else (245, 247, 250)
            fg_col = (255, 255, 255) if active else (30, 30, 30)
            pygame.draw.rect(screen, bg_col, rect, border_radius=5)
            pygame.draw.rect(screen, (110, 118, 128), rect, 1, border_radius=5)
            txt = font.render(label, True, fg_col)
            screen.blit(txt, txt.get_rect(center=rect.center))

        pygame.draw.rect(screen, (220, 53, 69), clear_rect, border_radius=5)
        clear_txt = font.render("Clear", True, (255, 255, 255))
        screen.blit(clear_txt, clear_txt.get_rect(center=clear_rect.center))

        screen.blit(canvas, (0, CANVAS_TOP))
        if drawing and current_tool in ("square", "right_tri", "eq_tri", "rhombus") and drag_start is not None:
            preview_surf = pygame.Surface((WIDTH, HEIGHT - CANVAS_TOP), pygame.SRCALPHA)
            draw_shape(preview_surf, current_tool, drag_start, mouse_pos, current_color, shape_thickness)
            screen.blit(preview_surf, (0, CANVAS_TOP))

        pygame.display.flip()


if __name__ == "__main__":
    main()
