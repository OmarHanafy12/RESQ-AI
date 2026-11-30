import pygame


class EventHandler:

    def __init__(self):
        self.paused = False
        self.running = True

    def handle_events(self):

        for event in pygame.event.get():

            # Close simulation
            if event.type == pygame.QUIT:
                self.running = False

            # Keyboard controls
            if event.type == pygame.KEYDOWN:

                # Press SPACE to pause or resume
                if event.key == pygame.K_SPACE:
                    self.paused = not self.paused

                # Press ESC to close
                if event.key == pygame.K_ESCAPE:
                    self.running = False

        return self.running