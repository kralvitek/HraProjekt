class Player:
    """Player entity with physics."""
    
    def __init__(self, x, y, skin=0):
        self.x = x
        self.y = y
        self.w = 44
        self.h = 44
        self.vx = 0.0
        self.vy = 0.0
        self.skin = skin
        self.g = 0.5
        self.max_vx = 8.0

    def update(self, left, right):
        """Update player physics."""
        # Horizontal movement
        if left:
            self.vx = max(self.vx - 0.6, -self.max_vx)
        elif right:
            self.vx = min(self.vx + 0.6, self.max_vx)
        else:
            self.vx *= 0.92

        # Apply velocity
        self.x += self.vx
        self.y += self.vy

        # Gravity
        self.vy += self.g

        # Wrap around screen
        from src.constants import WIDTH
        if self.x < -self.w:
            self.x = WIDTH
        elif self.x > WIDTH:
            self.x = -self.w

    def rect(self):
        """Get collision rect."""
        return (self.x, self.y, self.x + self.w, self.y + self.h)

    def get_pickup_rect(self):
        """Get pickup rect for coins."""
        margin = 10
        return (self.x - margin, self.y - margin, self.x + self.w + margin, self.y + self.h + margin)
