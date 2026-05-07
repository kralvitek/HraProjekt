class Enemy:
    def __init__(self, x, y, etype=0, platform_x_range=None):
        from src.constants import WIDTH
        self.x = x
        self.y = y
        self.etype = etype
        self.w = 24 if etype == 1 else 36
        self.h = 24
        self.vx = 2.0 if etype == 0 else 1.0
        self.platform_x_range = platform_x_range or (0, WIDTH)
        self.visible = True
        self.color = "#8B4513" if etype == 1 else "#e74c3c"

    def update(self, dx, dy, player=None):
        self.x += self.vx
        if self.x <= self.platform_x_range[0] or self.x + self.w >= self.platform_x_range[1]:
            self.vx *= -1
        self.y += dy

    def rect(self):
        return (self.x, self.y, self.x + self.w, self.y + self.h)

    def get_stomp_rect(self):
        return (self.x, self.y, self.x + self.w, self.y + 8)

    def get_kill_rect(self):
        return self.rect()
