import pygame, random, math
from biome import BIOME_CONFIG, Biome

class Enemy:
    def __init__(self, x, y, etype=0, biome=Biome.MEADOW):
        self.x = x
        self.y = y
        self.etype = etype
        self.w = 40
        self.h = 40
        self.rect = pygame.Rect(int(self.x), int(self.y), self.w, self.h)
        self.dir = random.choice([-1,1])
        self.speed = 1 + random.random()*1.5
        self.acc = 0.05 if self.etype == 2 else 0
        self.timer = 0
        self.amplitude = random.randint(20,50)
        self.base_y = y
        self.visible = True
        self.biome = biome

    def update(self, dt, dy):
        if dy and self.etype == 4:
            self.base_y += dy
        self.y += dy
        if self.etype == 1:
            self.x += self.dir * self.speed
        elif self.etype == 2:
            self.x += self.dir * self.speed
            self.speed += self.acc * self.dir
            if abs(self.speed) > 4:
                self.dir *= -1
        elif self.etype == 3:
            self.timer += 1
            if self.timer > 120:
                self.visible = not self.visible
                self.timer = 0
            if not self.visible and random.random() < 0.02:
                self.x += random.randint(-60,60)
                self.y += random.randint(-40,40)
        elif self.etype == 4:
            self.y = self.base_y + math.sin(pygame.time.get_ticks()/400.0) * self.amplitude
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def draw(self, surf):
        if not self.visible:
            return
        cfg = BIOME_CONFIG[self.biome]
        color = cfg["enemy"]
        pygame.draw.rect(surf, color, self.rect, border_radius=6)
        pygame.draw.circle(surf, (0,0,0), (self.rect.centerx, self.rect.centery - 4), 4)
