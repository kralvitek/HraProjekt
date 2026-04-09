"""
Pou Sky Jump - Tkinter OOP fallback (funguje bez pygame)

Spuštění:
  cd /Users/vitekkral/HraProjekt
  python3 pou_sky_jump.py
"""

# Zcela nový, samostatný Tkinter-based OOP game (není třeba pygame)
import tkinter as tk
import random
import time
import os
from math import sin
# pokus importovat utils pro save; pokud chybí, fallback na lokální funkce
try:
    from utils import load_save, save_game
except Exception:
    def load_save():
        return {"lifetime_coins": 0, "unlocked_skins": [0]}
    def save_game(data):
        pass

# constants (pokud existuje constants.py, použijeme; jinak výchozí)
try:
    from constants import WIDTH, HEIGHT, SKINS, FPS
except Exception:
    WIDTH, HEIGHT = 480, 720
    FPS = 60
    SKINS = [
        {"name": "Classic Pou", "color": (160, 100, 200), "cost": 0},
        {"name": "Green Pou", "color": (100, 200, 120), "cost": 50},
        {"name": "Space Pou", "color": (200, 200, 80), "cost": 150}
    ]

# jednoduché pomocné funkce
def rgb(c):
    return "#%02x%02x%02x" % c

class Platform:
    NORMAL, CLOUD, SPRING = 0,1,2
    def __init__(self, x, y, w=80, h=14, ptype=0, is_ground=False):
        self.x = x; self.y = y; self.w = w; self.h = h
        self.type = ptype
        self.used = False
        self.is_ground = bool(is_ground)
    def update(self, dy):
        self.y += dy
    def draw(self, canvas, biome_color):
        color = "#6ab04c" if self.type!=self.CLOUD else "#ffffff"
        canvas.create_rectangle(self.x, self.y, self.x+self.w, self.y+self.h, fill=color, outline="")

class Enemy:
    # types: 0 static,1 horiz,2 accelerating,3 vanish,4 vertical
    def __init__(self, x, y, etype=0):
        self.x = x; self.y = y; self.w=36; self.h=36
        self.etype = etype
        self.dir = random.choice([-1,1])
        self.speed = 1 + random.random()
        self.timer = 0
        self.base_y = y
        self.amplitude = random.randint(10,40)
        self.visible = True
    def update(self, dt, dy):
        self.y += dy
        if self.etype==1:
            self.x += self.dir * self.speed
            if self.x < 0 or self.x>WIDTH-self.w: self.dir *= -1
        elif self.etype==2:
            self.x += self.dir * self.speed
            self.speed += 0.02 * self.dir
            if abs(self.speed)>4: self.dir *= -1
        elif self.etype==3:
            self.timer += dt
            if self.timer>2000:
                self.visible = not self.visible
                self.timer = 0
        elif self.etype==4:
            self.y = self.base_y + sin(time.time()*2) * self.amplitude
    def rect(self):
        return (self.x, self.y, self.x+self.w, self.y+self.h)
    def draw(self, canvas):
        if not self.visible: return
        canvas.create_rectangle(self.x, self.y, self.x+self.w, self.y+self.h, fill="#e74c3c", outline="")

class Coin:
    def __init__(self, x, y):
        self.x = x; self.y = y; self.r = 8
    def update(self, dy):
        self.y += dy
    def draw(self, canvas):
        canvas.create_oval(self.x-self.r, self.y-self.r, self.x+self.r, self.y+self.r, fill="#ffd700", outline="")

class Player:
    def __init__(self, x, y, skin=0):
        self.x = x; self.y = y; self.w=44; self.h=44
        self.vx = 0; self.vy = 0
        self.skin = skin
    def update(self, left, right):
        speed = 5
        if left: self.vx = -speed
        elif right: self.vx = speed
        else: self.vx = 0
        self.vy += 0.5
        self.x += self.vx
        self.y += self.vy
        # wrap
        if self.x < -self.w//2: self.x = WIDTH - self.w//2
        if self.x > WIDTH - self.w//2: self.x = -self.w//2
    def rect(self):
        return (self.x, self.y, self.x+self.w, self.y+self.h)
    def draw(self, canvas):
        color = SKINS[self.skin]["color"] if 0<=self.skin<len(SKINS) else (160,100,200)
        canvas.create_oval(self.x, self.y, self.x+self.w, self.y+self.h, fill=rgb(color), outline="")
        # eyes
        cx = self.x + self.w/2; cy = self.y + self.h/2 - 6
        canvas.create_oval(cx-12, cy-6, cx-8, cy-2, fill="white", outline="")
        canvas.create_oval(cx+8, cy-6, cx+12, cy-2, fill="white", outline="")

class Game:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Pou Sky Jump (no pygame)")
        self.canvas = tk.Canvas(self.root, width=WIDTH, height=HEIGHT, bg="#87ceeb")
        self.canvas.pack()
        self.save = load_save()
        self.selected_skin = self.save.get("selected_skin", 0) if isinstance(self.save, dict) else 0
        # start on the ground (player bottom at screen bottom)
        self.player = Player(WIDTH//2-22, HEIGHT - 44, skin=self.selected_skin)
        self.platforms = []
        self.enemies = []
        self.coins = []
        self.score = 0
        self.coin_count = 0
        self.paused = False
        self.menu = True
        self.left = False; self.right = False
        self.init_menu()
        # key bindings
        self.root.bind("<KeyPress-Left>", lambda e: self.set_key("left", True))
        self.root.bind("<KeyRelease-Left>", lambda e: self.set_key("left", False))
        self.root.bind("<KeyPress-Right>", lambda e: self.set_key("right", True))
        self.root.bind("<KeyRelease-Right>", lambda e: self.set_key("right", False))
        self.root.bind("<KeyPress-p>", lambda e: self.toggle_pause())
        # bind 'r' for quick restart (will restart game when pressed)
        self.root.bind("<KeyPress-r>", lambda e: self.restart())
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
    def set_key(self, k, v):
        if k=="left": self.left = v
        if k=="right": self.right = v
    def init_menu(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(0,0,WIDTH,HEIGHT, fill="#1e272e", outline="")
        self.canvas.create_text(WIDTH//2,80, text="Pou Sky Jump", font=("Arial",36), fill="white")
        # buttons: start, skins, quit
        self.start_btn = (WIDTH//2-100,180, WIDTH//2+100, 230)
        self.skins_btn = (WIDTH//2-100,250, WIDTH//2+100, 300)
        self.quit_btn = (WIDTH//2-100,320, WIDTH//2+100, 370)
        for rect,txt in [(self.start_btn,"Start Game"),(self.skins_btn,"Skins"),(self.quit_btn,"Quit")]:
            x1,y1,x2,y2 = rect
            self.canvas.create_rectangle(x1,y1,x2,y2, fill="#44bd32", outline="")
            self.canvas.create_text((x1+x2)//2,(y1+y2)//2, text=txt, font=("Arial",16), fill="white")
        self.canvas.create_text(WIDTH//2,430, text=f"Lifetime Coins: {self.save.get('lifetime_coins',0)}", fill="#ffd700", font=("Arial",14))
        self.canvas.bind("<Button-1>", self.menu_click)
    def menu_click(self, ev):
        x,y = ev.x, ev.y
        def inside(rect):
            x1,y1,x2,y2 = rect; return x1<=x<=x2 and y1<=y<=y2
        if inside(self.start_btn):
            self.canvas.unbind("<Button-1>")
            self.start_game()
        elif inside(self.skins_btn):
            self.canvas.unbind("<Button-1>")
            self.show_skins()
        elif inside(self.quit_btn):
            self.root.destroy()
    def show_skins(self):
        self.canvas.delete("all")
        self.canvas.create_text(WIDTH//2,60, text="Skins", font=("Arial",28), fill="white")
        y = 120
        unlocked = set(self.save.get("unlocked_skins", [0]))
        for i,s in enumerate(SKINS):
            box = (80, y, WIDTH-80, y+80)
            self.canvas.create_rectangle(*box, fill="#2f3640", outline="")
            color = rgb(s["color"])
            self.canvas.create_oval(100, y+10, 180, y+70, fill=color, outline="")
            self.canvas.create_text(210, y+40, text=s["name"], anchor="w", fill="white")
            status = "Unlocked" if i in unlocked else f"Cost: {s['cost']}"
            self.canvas.create_text(WIDTH-120, y+40, text=status, fill="#ffd700")
            y += 100
        self.canvas.create_text(WIDTH//2, HEIGHT-40, text="Click skin to buy/select, Back to return", fill="white")
        self.canvas.bind("<Button-1>", self.skins_click)
    def skins_click(self, ev):
        x,y = ev.x, ev.y
        unlocked = set(self.save.get("unlocked_skins", [0]))
        idx = (y-120)//100
        if 0<=idx<len(SKINS):
            if idx in unlocked:
                self.selected_skin = idx
            else:
                cost = SKINS[idx]["cost"]
                if self.save.get("lifetime_coins",0) >= cost:
                    self.save["lifetime_coins"] -= cost
                    unlocked.add(idx)
                    self.save["unlocked_skins"] = list(unlocked)
                    self.selected_skin = idx
                    save_game(self.save)
        # back on any click outside boxes
        if y > HEIGHT-80:
            self.canvas.unbind("<Button-1>")
            self.init_menu()
    def start_game(self):
        # initialize run state (player starts on ground)
        self.player = Player(WIDTH//2-22, HEIGHT - 44, skin=self.selected_skin)
        self.platforms = []
        self.enemies = []
        self.coins = []
        self.score = 0
        self.coin_count = 0
        # initial gap chosen to be safely within default jump range (~108 px)
        initial_gap = 108
        for i in range(8):
            x = random.randint(0, WIDTH-100)
            y = HEIGHT - (i+1) * initial_gap  # platforms above ground so first jump is upwards
            ptype = Platform.NORMAL
            if random.random() < 0.12:
                ptype = Platform.SPRING
            elif random.random() < 0.18:
                ptype = Platform.CLOUD
            self.platforms.append(Platform(x, y, ptype=ptype))
        # add permanent ground platform so player cannot die immediately
        ground = Platform(0, HEIGHT - 10, w=WIDTH, h=10, ptype=Platform.NORMAL, is_ground=True)
        self.platforms.append(ground)
        self.menu = False
        self.canvas.unbind("<Button-1>")
        self.loop()

    def loop(self):
        if self.menu: return
        if self.paused:
            self.root.after(100, self.loop)
            return

        # update
        self.player.update(self.left, self.right)

        # compute jump boost based on how high (score). higher score => stronger jump, capped.
        # extra increases slowly with score; cap to avoid runaway
        extra = min(self.score / 300.0, 8.0)  # extra up to 8
        base_jump = 12.0
        # effective jump velocity magnitude = base_jump + extra

        # platform collisions (only if falling)
        if self.player.vy > 0:
            for p in self.platforms:
                # landing detection (tolerance window)
                if (self.player.x + self.player.w > p.x and self.player.x < p.x + p.w
                    and self.player.y + self.player.h > p.y and self.player.y + self.player.h < p.y + p.h + 12):
                    if p.type == Platform.CLOUD and p.used:
                        continue
                    # set vy based on platform type and current extra (higher = bigger negative vy)
                    if p.type == Platform.SPRING:
                        self.player.vy = -(18 + extra)  # very strong spring jump
                    else:
                        # normal jump scales with extra
                        self.player.vy = -(base_jump + extra)
                    if p.type == Platform.CLOUD:
                        p.used = True
                    break

        # enemies update
        for e in list(self.enemies):
            e.update(16, 0)
            # player collision
            if e.visible:
                ex1,ey1,ex2,ey2 = e.rect()
                px1,py1,px2,py2 = self.player.rect()
                if not (px2 < ex1 or px1 > ex2 or py2 < ey1 or py1 > ey2):
                    # if landing on enemy top
                    if self.player.vy > 0 and (py2 - ey1) < 20:
                        self.player.vy = -12
                        e.visible = False
                    else:
                        self.game_over()
                        return
        # coins collision
        for c in list(self.coins):
            if (self.player.x + self.player.w > c.x - c.r and self.player.x < c.x + c.r
                and self.player.y + self.player.h > c.y - c.r and self.player.y < c.y + c.r):
                try:
                    self.coins.remove(c)
                except ValueError:
                    pass
                self.coin_count += 1
                self.save["lifetime_coins"] = self.save.get("lifetime_coins",0) + 1
                save_game(self.save)
        # scroll
        scroll = 0
        threshold = HEIGHT*0.4
        if self.player.y < threshold:
            scroll = int(threshold - self.player.y)
            self.player.y += scroll
            self.score += scroll
        # move objects
        for p in list(self.platforms):
            p.update(scroll)
            # never remove ground platform even if it goes below screen
            if p.y > HEIGHT and not getattr(p, "is_ground", False):
                try: self.platforms.remove(p)
                except: pass
        for e in list(self.enemies):
            e.update(16, scroll)
            if e.y > HEIGHT+100 or e.x < -200 or e.x > WIDTH+200:
                try: self.enemies.remove(e)
                except: pass
        for c in list(self.coins):
            c.update(scroll)
            if c.y > HEIGHT+50:
                try: self.coins.remove(c)
                except: pass
        # spawn new platforms until enough
        while len(self.platforms) < 8:
            top_y = min([p.y for p in self.platforms]) if self.platforms else HEIGHT
            # compute current max reachable jump height (h = v^2/(2*g), g ~ 0.5)
            v = base_jump + extra
            max_jump = (v * v) / (2 * 0.5)  # simplifies to v^2
            # keep spacing safely below max_jump (80% of it) and within sensible bounds
            max_gap = max(60, min(int(max_jump * 0.8), 160))
            ny = top_y - random.randint(60, max_gap)
            ptype = Platform.NORMAL
            r = random.random()
            if r < 0.12:
                ptype = Platform.SPRING
            elif r < 0.22:
                ptype = Platform.CLOUD
            p = Platform(random.randint(0, WIDTH-100), ny, ptype=ptype)
            self.platforms.append(p)
            if random.random() < 0.25:
                self.coins.append(Coin(p.x + p.w//2, p.y - 18))
            if random.random() < 0.08:
                et = random.randint(0,4)
                self.enemies.append(Enemy(p.x + random.randint(-10,60), p.y - 60, et))

        # kontrola pádu pod spodní hranu -> smrt hráče
        if self.player.y > HEIGHT:
            self.game_over()
            return

        # draw
        self.draw()
        # next frame
        self.root.after(int(1000/FPS), self.loop)
    def draw(self):
        self.canvas.delete("all")
        # background simple
        self.canvas.create_rectangle(0,0,WIDTH,HEIGHT, fill="#87ceeb", outline="")
        for p in self.platforms: p.draw(self.canvas, None)
        for e in self.enemies: e.draw(self.canvas)
        for c in self.coins: c.draw(self.canvas)
        self.player.draw(self.canvas)
        # HUD
        self.canvas.create_text(10,10, anchor="nw", text=f"Height: {int(self.score)}", fill="white", font=("Arial",12))
        self.canvas.create_text(10,30, anchor="nw", text=f"Coins: {self.coin_count}", fill="#ffd700", font=("Arial",12))
    def toggle_pause(self):
        self.paused = not self.paused
    def restart(self):
        """Restart the current run immediately."""
        # Unbind any gameover click handler if present
        try:
            self.canvas.unbind("<Button-1>")
        except Exception:
            pass
        # Re-initialize run state by starting a new game
        self.start_game()
    def gameover_click(self, ev):
        """Click on game over overlay -> go back to main menu."""
        try:
            self.canvas.unbind("<Button-1>")
        except Exception:
            pass
        self.init_menu()
    def game_over(self):
        # show game over overlay and offer restart or return to menu
        self.canvas.delete("overlay")  # safe clear tag if exists
        # overlay background
        self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="black", stipple="gray25", tags="overlay")
        self.canvas.create_text(WIDTH//2, HEIGHT//2 - 20, text="Game Over", font=("Arial",28), fill="white", tags="overlay")
        self.canvas.create_text(WIDTH//2, HEIGHT//2 + 10, text="Press R to Restart", font=("Arial",16), fill="white", tags="overlay")
        self.canvas.create_text(WIDTH//2, HEIGHT//2 + 36, text="Click to return to Menu", font=("Arial",12), fill="white", tags="overlay")
        # stop game loop updates by setting menu state (loop returns early)
        self.menu = True
        # bind click on overlay to return to menu
        self.canvas.bind("<Button-1>", self.gameover_click)
        # Note: 'r' key is already globally bound to restart() in __init__
        # Save progress
        save_game(self.save)
    def on_close(self):
        save_game(self.save)
        self.root.destroy()
    def run(self):
        self.root.mainloop()

if __name__=="__main__":
    Game().run()
