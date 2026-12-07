import pygame

from config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_TITLE,
    WHITE
)

from events import EventHandler


class SimulationEngine:

    def __init__(self):

        pygame.init()

        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT)
        )

        pygame.display.set_caption(WINDOW_TITLE)

        self.clock = pygame.time.Clock()
        self.event_handler = EventHandler()

        self.fps = 60

    def update(self):
        if self.event_handler.paused:
            return

        # Simulation updates will be added here

    def render(self):

        self.screen.fill(WHITE)

        # Drawing will be added here

        pygame.display.flip()

    def run(self):

        while self.event_handler.running:

            self.event_handler.handle_events()

            self.update()
            self.render()

            self.clock.tick(self.fps)

        pygame.quit()