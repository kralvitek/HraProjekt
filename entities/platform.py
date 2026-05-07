class Platform:
    NORMAL = 0
    CLOUD = 1
    SPRING = 2

    def __init__(self, x, y, w=100, h=20, ptype=NORMAL, is_ground=False):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.type = ptype
        self.used = False  # For cloud platforms
        self.is_ground = is_ground

    def update(self, scroll):
        """Apply camera scroll."""
        self.y += scroll
