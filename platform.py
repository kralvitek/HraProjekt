"""Platform module: OOP PlatformType enum and Platform class used by the game."""
import pygame
from enum import Enum
from constants import PLATFORM_WIDTH, PLATFORM_HEIGHT
from biome import Biome, BIOME_CONFIG

class PlatformType(Enum):
    NORMAL = 0
    CLOUD = 1
    SPRING = 2

class Platform:
    def __init__(self, x: float, y: float, ptype: PlatformType = PlatformType.NORMAL, biome: Biome = Biome.MEADOW):
        self.x = float(x)
        self.y = float(y)
        self.w = PLATFORM_WIDTH
        self.h = PLATFORM_HEIGHT
        self.type = ptype
        self.used = False  # for cloud platforms (disappear after use)
        self.biome = biome
        # ensure integer rect coordinates for pygame
        self.rect = pygame.Rect(int(self.x), int(self.y), int(self.w), int(self.h))

    def update(self, dy: float):
        # Camera scroll moves platforms by dy
        self.y += dy
        self.rect.y = int(self.y)

    def draw(self, surf):
        cfg = BIOME_CONFIG[self.biome]
        color = cfg["cloud"] if self.type == PlatformType.CLOUD else cfg["platform"]
        pygame.draw.rect(surf, color, self.rect, border_radius=6)
        if self.type == PlatformType.SPRING:
            cx = self.rect.centerx
            cy = self.rect.y - 6
            pygame.draw.circle(surf, (200, 200, 0), (cx, cy), 6)

    def __repr__(self):
        return f"<Platform {self.type.name} x={self.x:.1f} y={self.y:.1f} used={self.used}>"
