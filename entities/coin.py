import math

class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.r = 6  # radius
        self.phase = 0

    def update(self, dt, scroll):
        """Update coin animation and apply camera scroll."""
        self.phase += dt * 0.01  # Bobbing animation
        self.y += scroll

    def rect(self):
        """Return (x1, y1, x2, y2) collision rect."""
        return (self.x - self.r, self.y - self.r, self.x + self.r, self.y + self.r)
