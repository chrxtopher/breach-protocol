import sys

import pygame

class BreachProtocol:
    def __init__(self):
        pygame.init()
        self.clock = pygame.time.Clock()
        self.screen = pygame.display.set_mode((1200, 800))
        self.background = (10, 15, 28)
        pygame.display.set_caption("Breach Protocol")


    def run(self) -> None:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.screen.fill(self.background)

            pygame.display.flip()
            self.clock.tick(60)