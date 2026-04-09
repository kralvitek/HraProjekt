import pygame, math
from constants import PLAYER_WIDTH, PLAYER_HEIGHT, GRAVITY, SKINS, WIDTH
from platform import PlatformType

class Player:
    def __init__(self, x, y, skin=0):
        self.x = x
        self.y = y
        self.w = PLAYER_WIDTH
        self.h = PLAYER_HEIGHT
        self.rect = pygame.Rect(int(self.x), int(self.y), self.w, self.h)
        self.vx = 0
        self.vy = 0
        self.skin = skin
        self.on_platform = False

    def update(self, keys, platforms, enemies, coins, dt):
        speed = 5
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -speed
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = speed
        else:
            self.vx = 0

        self.x += self.vx
        # Wrap horizontally
        if self.x < -self.w // 2:
            self.x = WIDTH - self.w // 2
        if self.x > WIDTH - self.w // 2:
            self.x = -self.w // 2

        self.vy += GRAVITY
        self.y += self.vy

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

        if self.vy > 0:
            for p in platforms:
                if self.rect.colliderect(p.rect) and (self.rect.bottom - p.rect.top) < 25 and (self.rect.bottom - p.rect.top) > 0:
                    if p.type == PlatformType.CLOUD and p.used:
                        continue
                    if p.type == PlatformType.SPRING:
                        self.vy = -18
                    else:
                        self.vy = -12
                    if p.type == PlatformType.CLOUD:
                        p.used = True
                    self.on_platform = True
                    break

        for e in enemies:
            if not getattr(e, "visible", True):
                continue
            if self.rect.colliderect(e.rect):
                if self.vy > 0 and (self.rect.bottom - e.rect.top) < 25:
                    self.vy = -12
                    e.visible = False
                else:
                    return False

        picked = []
        for c in list(coins):
            if self.rect.colliderect(c.rect):
                picked.append(c)
                try:
                    coins.remove(c)
                except ValueError:
                    pass

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        return picked if picked else None

    def draw(self, surf):
        skin_color = SKINS[self.skin]["color"]
        body_rect = pygame.Rect(int(self.x), int(self.y), self.w, self.h)
        pygame.draw.ellipse(surf, skin_color, body_rect)
        ex = body_rect.centerx
        ey = body_rect.centery - 6
        pygame.draw.circle(surf, (255,255,255), (ex-10, ey), 6)
        pygame.draw.circle(surf, (255,255,255), (ex+10, ey), 6)
        pygame.draw.circle(surf, (0,0,0), (ex-10, ey), 3)
        pygame.draw.circle(surf, (0,0,0), (ex+10, ey), 3)
        pygame.draw.arc(surf, (0,0,0), (ex-12, ey, 24, 20), math.pi/8, 7*math.pi/8, 2)
