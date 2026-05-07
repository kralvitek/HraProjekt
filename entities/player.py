class Player:
    def __init__(self, x, y, skin=0):
        self.x = x
        self.y = y
        self.w = 44
        self.h = 44
        self.vx = 0
        self.vy = 0
        self.skin = skin
        self.g = 0.5  # Vráceno na originální 0.5
        self.max_vx = 8.0

    def update(self, left, right):
        # Horizontal movement
        if left:
            self.vx = max(self.vx - 0.6, -self.max_vx)
        elif right:
            self.vx = min(self.vx + 0.6, self.max_vx)
        else:
            self.vx *= 0.92  # friction

        # Apply velocity
        self.x += self.vx
        self.y += self.vy

        # Gravity
        self.vy += self.g

        # Wrap around screen horizontally
        if self.x < -self.w:
            self.x = 800
        elif self.x > 800:
            self.x = -self.w

    def rect(self):
        """Return (x1, y1, x2, y2) collision rect."""
        return (self.x, self.y, self.x + self.w, self.y + self.h)

    def get_pickup_rect(self):
        """Return expanded rect for coin pickup (larger than player)."""
        margin = 10
        return (self.x - margin, self.y - margin, self.x + self.w + margin, self.y + self.h + margin)
