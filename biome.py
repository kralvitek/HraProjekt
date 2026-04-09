from enum import Enum

class Biome(Enum):
    MEADOW = 0
    SPACE = 1
    HELL = 2

BIOME_CONFIG = {
    Biome.MEADOW: {
        "bg": (135, 206, 235),
        "platform": (80, 200, 120),
        "enemy": (180, 50, 50),
        "cloud": (255, 255, 255),
    },
    Biome.SPACE: {
        "bg": (10, 10, 30),
        "platform": (100, 100, 180),
        "enemy": (200, 180, 255),
        "cloud": (180, 180, 255),
    },
    Biome.HELL: {
        "bg": (40, 10, 10),
        "platform": (180, 80, 30),
        "enemy": (255, 120, 60),
        "cloud": (100, 40, 40),
    }
}
