WIDTH = 500
HEIGHT = 600
FPS = 60

SKINS = [
    {"name": "Pou", "color": (160, 100, 200), "cost": 0},
    {"name": "Red", "color": (231, 76, 60), "cost": 50},
    {"name": "Blue", "color": (52, 152, 219), "cost": 75},
    {"name": "Green", "color": (46, 204, 113), "cost": 100},
]

# Biome thresholds
BIOME_THRESHOLDS = [
    {"score": 0, "name": "ground", "bg_color": "#3d2b1f", "platform_color": "#795548"},
    {"score": 7500, "name": "grass", "bg_color": "#2ecc71", "platform_color": "#1b3022"},
    {"score": 17500, "name": "sky", "bg_color": "#3498db", "platform_color": "#7f8c8d"},
]

# Enemy spawn params by biome
ENEMY_SPAWN_PARAMS = {
    "ground": {"max_enemies": 1, "base_chance": 0.02, "brown_spawn": False},
    "grass": {"max_enemies": 2, "base_chance": 0.05, "brown_spawn": True},
    "sky": {"max_enemies": 3, "base_chance": 0.09, "brown_spawn": True},
}

PLATFORM_SPAWN_PARAMS = {
    "ground": {"cloud_chance": 0.10, "spring_chance": 0.13},
    "grass": {"cloud_chance": 0.25, "spring_chance": 0.28},
    "sky": {"cloud_chance": 0.50, "spring_chance": 0.53},
}
