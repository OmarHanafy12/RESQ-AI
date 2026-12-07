import pygame
from scenarios.demo_environment import build_demo_environment
from visualization.renderer import EnvironmentRenderer

LEGEND_WIDTH = 240   # مساحة الـ Legend على يمين الخريطة
MARGIN = 20
BG_COLOR = (15, 18, 24)


def main():
    pygame.init()
    environment = build_demo_environment()
    cell_size = 40

    map_w = environment.width * cell_size
    map_h = environment.height * cell_size
    legend_h = 44 + (cell_size + 8) * 7   # ارتفاع الـ Legend (7 عناصر)

    screen_width = map_w + MARGIN * 2 + LEGEND_WIDTH
    screen_height = environment.height * cell_size + 80
    screen = pygame.display.set_mode((screen_width, screen_height))
    pygame.display.set_caption("RESQ-AI - Hospital Visualization")

    renderer = EnvironmentRenderer(
        screen, environment, cell_size=cell_size, offset_x=MARGIN, offset_y=MARGIN
    )

    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill(BG_COLOR)
        renderer.render()
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()