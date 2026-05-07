class Enemy:
    def __init__(self, x, y, etype=0, platform_x_range=None):
        self.x = x
        self.y = y
        self.etype = etype  # 0 = red, 1 = brown
        self.w = 24 if etype == 1 else 36
        self.h = 24
        self.vx = 2.0 if etype == 0 else 1.0
        self.platform_x_range = platform_x_range or (0, 800)
        self.visible = True
        self.color = "#8B4513" if etype == 1 else "#e74c3c"

    def update(self, dx, dy, player=None):
        """Update enemy position. dx for platform updates, dy for camera scroll."""
        # Horizontal patrol
        self.x += self.vx
        if self.x <= self.platform_x_range[0] or self.x + self.w >= self.platform_x_range[1]:
            self.vx *= -1

        # Apply camera scroll
        self.y += dy

    def rect(self):
        """Return (x1, y1, x2, y2) collision rect."""
        return (self.x, self.y, self.x + self.w, self.y + self.h)

    def get_stomp_rect(self):
        """Return rect for stomp detection (top of enemy)."""
        stomp_margin = 8
        return (self.x, self.y, self.x + self.w, self.y + stomp_margin)

    def get_kill_rect(self):
        """Return rect for side/bottom collision (full body)."""
        return self.rect()
