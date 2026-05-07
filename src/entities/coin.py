class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.r = 6
        self.phase = 0

    def update(self, dt, scroll):
        self.phase += dt * 0.01
        self.y += scroll

    def rect(self):
        return (self.x - self.r, self.y - self.r, self.x + self.r, self.y + self.r)
