import pygame

class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.r = 10
        self.rect = pygame.Rect(int(self.x - self.r), int(self.y - self.r), self.r*2, self.r*2)

    def update(self, dy):
        self.y += dy
        self.rect.y = int(self.y - self.r)

    def draw(self, surf):
        pygame.draw.circle(surf, (255,215,0), (int(self.x), int(self.y)), self.r)
        pygame.draw.circle(surf, (255,255,180), (int(self.x-3), int(self.y-3)), 4)
