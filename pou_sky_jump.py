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
from math import sin, pi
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

# target FPS (snížíme pro plynulejší chod na slabších strojích)
TARGET_FPS = min(30, FPS)

# jednoduché pomocné funkce
def rgb(c):
	return "#%02x%02x%02x" % c

# přidané helpery — clamp a darker (nutné pro textury/gradienty)
def clamp(v, a, b):
	return max(a, min(b, v))

def darker(hex_or_rgb, factor):
	# přijme "#rrggbb" nebo rgb tuple, vrátí hex string tmavší o factor
	if isinstance(hex_or_rgb, tuple):
		r,g,b = hex_or_rgb
	else:
		s = hex_or_rgb.lstrip("#")
		try:
			r,g,b = int(s[0:2],16), int(s[2:4],16), int(s[4:6],16)
		except Exception:
			# pokud nevalidní vstup, vrať šedou
			return "#333333"
	r = int(clamp(int(r*factor), 0, 255))
	g = int(clamp(int(g*factor), 0, 255))
	b = int(clamp(int(b*factor), 0, 255))
	return "#%02x%02x%02x" % (r,g,b)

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
        # texturovaná plošina: základ, vrchní lišta a proužky
        base = "#6ab04c" if self.type != self.CLOUD else "#ffffff"
        top = darker(base, 0.85)
        canvas.create_rectangle(self.x, self.y, self.x+self.w, self.y+self.h, fill=base, outline="")
        # top highlight
        canvas.create_rectangle(self.x, self.y, self.x+self.w, self.y+4, fill=top, outline="")
        # thin stripes for texture
        stripe_color = darker(base, 0.7)
        sx = int(self.x) + 4
        while sx < self.x + self.w - 8:
            canvas.create_line(sx, self.y+6, sx+8, self.y+6, fill=stripe_color)
            sx += 16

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
        # dt in milliseconds, scale movement so independent of frame rate
        self.y += dy
        tscale = (dt / 16.0) if dt > 0 else 1.0
        if self.etype == 1:
            self.x += self.dir * self.speed * tscale
            if self.x < 0 or self.x > WIDTH - self.w:
                self.dir *= -1
        elif self.etype == 2:
            self.x += self.dir * self.speed * tscale
            self.speed += 0.02 * self.dir * tscale
            if abs(self.speed) > 6:
                self.dir *= -1
        elif self.etype == 3:
            self.timer += dt
            if self.timer > 1200:
                self.visible = not self.visible
                self.timer = 0
            if not self.visible and random.random() < 0.02 * tscale:
                self.x += random.randint(-40, 40)
                self.y += random.randint(-20, 20)
        elif self.etype == 4:
            self.y = self.base_y + sin(time.time() * 3.0) * self.amplitude
    def rect(self):
        return (self.x, self.y, self.x+self.w, self.y+self.h)
    def draw(self, canvas):
        if not self.visible: return
        canvas.create_rectangle(self.x, self.y, self.x+self.w, self.y+self.h, fill="#e74c3c", outline="")

class Coin:
    def __init(self, x, y):
        self.x = x; self.y = y; self.r = 8
        self.phase = random.random() * 2 * pi
    def update(self, dt, dy=0):
        # dt in ms, dy camera shift
        self.phase += (dt / 1000.0) * 8.0  # speed of bobbing
        self.y += dy
    def draw(self, canvas):
        bob = sin(self.phase) * 4.0
        canvas.create_oval(self.x-self.r, self.y-self.r + bob, self.x+self.r, self.y+self.r + bob, fill="#ffd700", outline="")

class Player:
    def __init__(self, x, y, skin=0):
        self.x = x; self.y = y; self.w=44; self.h=44
        self.vx = 0; self.vy = 0
        self.skin = skin
    def update(self, left, right):
        # smoother horizontal control: accelerate toward target vx
        max_speed = 6.5
        target = 0
        if left:
            target = -max_speed
        elif right:
            target = max_speed
        # simple smoothing
        self.vx += (target - self.vx) * 0.28
        # vertical physics
        self.vy += 0.48
        # apply movement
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
        self.bg_drawn = False
        # do NOT draw background here (would cover the menu)
        # background is drawn when a game run starts (start_game -> draw_background)
        # pooling of canvas items for performance
        self.platform_ids = []
        self.enemy_ids = []
        self.coin_ids = []
        self.player_id = None
        self.hud_ids = {"height": None, "coins": None}
        self.last_time = None

    def set_key(self, k, v):
        if k=="left": self.left = v
        if k=="right": self.right = v

    def init_menu(self):
        # ensure any previously drawn background is removed before drawing menu
        try:
            self.canvas.delete("bg")
        except Exception:
            pass
        # remove any leftover tag bindings for safety
        for t in ("btn_start","btn_skins","btn_quit","menu_btn","overlay"):
            try:
                self.canvas.tag_unbind(t, "<Button-1>")
            except Exception:
                pass
        self.canvas.delete("all")
        self.canvas.create_rectangle(0,0,WIDTH,HEIGHT, fill="#1e272e", outline="")
        self.canvas.create_text(WIDTH//2,80, text="Pou Sky Jump", font=("Arial",36), fill="white")

        # buttons: start, skins, quit (create items with tags and tag_bind)
        self.start_btn_rect = (WIDTH//2-100,180, WIDTH//2+100, 230)
        self.skins_btn_rect = (WIDTH//2-100,250, WIDTH//2+100, 300)
        self.quit_btn_rect  = (WIDTH//2-100,320, WIDTH//2+100, 370)

        # create rectangles and texts with tags
        x1,y1,x2,y2 = self.start_btn_rect
        self.canvas.create_rectangle(x1,y1,x2,y2, fill="#44bd32", outline="", tags=("btn_start","menu_btn"))
        self.canvas.create_text((x1+x2)//2,(y1+y2)//2, text="Start Game", font=("Arial",16), fill="white", tags=("btn_start","menu_btn"))
        self.canvas.create_rectangle(*self.skins_btn_rect, fill="#44bd32", outline="", tags=("btn_skins","menu_btn"))
        self.canvas.create_text((self.skins_btn_rect[0]+self.skins_btn_rect[2])//2,(self.skins_btn_rect[1]+self.skins_btn_rect[3])//2, text="Skins", font=("Arial",16), fill="white", tags=("btn_skins","menu_btn"))
        self.canvas.create_rectangle(*self.quit_btn_rect, fill="#44bd32", outline="", tags=("btn_quit","menu_btn"))
        self.canvas.create_text((self.quit_btn_rect[0]+self.quit_btn_rect[2])//2,(self.quit_btn_rect[1]+self.quit_btn_rect[3])//2, text="Quit", font=("Arial",16), fill="white", tags=("btn_quit","menu_btn"))

        # HUD text
        self.canvas.create_text(WIDTH//2,430, text=f"Lifetime Coins: {self.save.get('lifetime_coins',0)}", fill="#ffd700", font=("Arial",14), tags="menu_hud")

        # bind tag events (more robust than global bind)
        self.canvas.tag_bind("btn_start", "<Button-1>", self.on_start_click)
        self.canvas.tag_bind("btn_skins", "<Button-1>", self.on_skins_click)
        self.canvas.tag_bind("btn_quit",  "<Button-1>", self.on_quit_click)

    def on_start_click(self, ev):
        # safety: unbind menu tag events and start
        for t in ("btn_start","btn_skins","btn_quit","menu_btn"):
            try: self.canvas.tag_unbind(t, "<Button-1>")
            except: pass
        self.start_game()

    def on_skins_click(self, ev):
        for t in ("btn_start","btn_skins","btn_quit","menu_btn"):
            try: self.canvas.tag_unbind(t, "<Button-1>")
            except: pass
        self.show_skins()

    def on_quit_click(self, ev):
        self.root.destroy()

    def start_game(self):
        # ensure menu tag bindings are removed
        for t in ("btn_start","btn_skins","btn_quit","menu_btn"):
            try: self.canvas.tag_unbind(t, "<Button-1>")
            except: pass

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

        # draw background once for the run
        self.draw_background()
        self.menu = False
        # don't use global unbind; tag_unbind handled above

        # create canvas items (pool) for current entities
        self._create_canvas_items()

        # prepare timing
        self.last_time = time.time()
        self.loop()

    # New helper: create canvas items for all current objects
    def _create_canvas_items(self):
        # clear old ids
        for lst in (self.platform_ids, self.enemy_ids, self.coin_ids):
            for iid in lst:
                try: self.canvas.delete(iid)
                except: pass
            lst.clear()
        # platforms
        for p in self.platforms:
            # single rect for platform
            iid = self.canvas.create_rectangle(p.x, p.y, p.x+p.w, p.y+p.h, fill="#6ab04c", outline="", tags="entities")
            self.platform_ids.append(iid)
        # enemies
        for e in self.enemies:
            iid = self.canvas.create_rectangle(e.x, e.y, e.x+e.w, e.y+e.h, fill="#e74c3c", outline="", tags="entities")
            self.enemy_ids.append(iid)
        # coins
        for c in self.coins:
            iid = self.canvas.create_oval(c.x-c.r, c.y-c.r, c.x+c.r, c.y+c.r, fill="#ffd700", outline="", tags="entities")
            self.coin_ids.append(iid)
        # player
        if self.player_id:
            try: self.canvas.delete(self.player_id)
            except: pass
        color = rgb(SKINS[self.player.skin]["color"]) if 0<=self.player.skin<len(SKINS) else rgb((160,100,200))
        self.player_id = self.canvas.create_oval(self.player.x, self.player.y, self.player.x+self.player.w, self.player.y+self.player.h, fill=color, outline="", tags="entities")
        # HUD
        if self.hud_ids["height"]:
            try:
                self.canvas.delete(self.hud_ids["height"])
                self.canvas.delete(self.hud_ids["coins"])
            except: pass
        self.hud_ids["height"] = self.canvas.create_text(10,10, anchor="nw", text=f"Height: {int(self.score)}", fill="white", font=("Arial",12), tags="entities")
        self.hud_ids["coins"] = self.canvas.create_text(10,30, anchor="nw", text=f"Coins: {self.coin_count}", fill="#ffd700", font=("Arial",12), tags="entities")

    # New helper: update existing canvas items positions/colors instead of re-creating them
    def _update_canvas_items(self):
        # sync platforms
        # ensure ids length matches objects length
        while len(self.platform_ids) < len(self.platforms):
            p = self.platforms[len(self.platform_ids)]
            iid = self.canvas.create_rectangle(p.x, p.y, p.x+p.w, p.y+p.h, fill="#6ab04c", outline="", tags="entities")
            self.platform_ids.append(iid)
        while len(self.platform_ids) > len(self.platforms):
            iid = self.platform_ids.pop()
            try: self.canvas.delete(iid)
            except: pass
        for iid, p in zip(self.platform_ids, self.platforms):
            self.canvas.coords(iid, p.x, p.y, p.x+p.w, p.y+p.h)
            # optionally change color for cloud
            col = "#ffffff" if p.type==Platform.CLOUD else "#6ab04c"
            self.canvas.itemconfig(iid, fill=col)

        # sync enemies
        while len(self.enemy_ids) < len(self.enemies):
            e = self.enemies[len(self.enemy_ids)]
            iid = self.canvas.create_rectangle(e.x, e.y, e.x+e.w, e.y+e.h, fill="#e74c3c", outline="", tags="entities")
            self.enemy_ids.append(iid)
        while len(self.enemy_ids) > len(self.enemies):
            iid = self.enemy_ids.pop()
            try: self.canvas.delete(iid)
            except: pass
        for iid, e in zip(self.enemy_ids, self.enemies):
            if not e.visible:
                self.canvas.itemconfigure(iid, state='hidden')
            else:
                self.canvas.itemconfigure(iid, state='normal')
                self.canvas.coords(iid, e.x, e.y, e.x+e.w, e.y+e.h)

        # sync coins
        while len(self.coin_ids) < len(self.coins):
            c = self.coins[len(self.coin_ids)]
            iid = self.canvas.create_oval(c.x-c.r, c.y-c.r, c.x+c.r, c.y+c.r, fill="#ffd700", outline="", tags="entities")
            self.coin_ids.append(iid)
        while len(self.coin_ids) > len(self.coins):
            iid = self.coin_ids.pop()
            try: self.canvas.delete(iid)
            except: pass
        for iid, c in zip(self.coin_ids, self.coins):
            bob = sin(c.phase) * 4.0
            self.canvas.coords(iid, c.x-c.r, c.y-c.r + bob, c.x+c.r, c.y+c.r + bob)

        # update player
        if self.player_id is None:
            color = rgb(SKINS[self.player.skin]["color"]) if 0<=self.player.skin<len(SKINS) else rgb((160,100,200))
            self.player_id = self.canvas.create_oval(self.player.x, self.player.y, self.player.x+self.player.w, self.player.y+self.player.h, fill=color, outline="", tags="entities")
        else:
            self.canvas.coords(self.player_id, self.player.x, self.player.y, self.player.x+self.player.w, self.player.y+self.player.h)
            color = rgb(SKINS[self.player.skin]["color"]) if 0<=self.player.skin<len(SKINS) else rgb((160,100,200))
            self.canvas.itemconfig(self.player_id, fill=color)

        # HUD
        self.canvas.itemconfig(self.hud_ids["height"], text=f"Height: {int(self.score)}")
        self.canvas.itemconfig(self.hud_ids["coins"], text=f"Coins: {self.coin_count}")

    def loop(self):
        if self.menu: return
        if self.paused:
            self.root.after(100, self.loop)
            return

        # compute real dt (ms)
        now = time.time()
        if self.last_time is None:
            dt = 1000.0 / TARGET_FPS
        else:
            dt = (now - self.last_time) * 1000.0
        self.last_time = now

        # update physics etc. using dt scaling (scale = dt/16)
        scale = dt / 16.0

        # update player with smoothing (unchanged signature)
        self.player.update(self.left, self.right)

        # compute jump boost
        extra = min(self.score / 300.0, 8.0)
        base_jump = 12.0

        # platform collisions (only if falling)
        if self.player.vy > 0:
            for p in self.platforms:
                if (self.player.x + self.player.w > p.x and self.player.x < p.x + p.w
                    and self.player.y + self.player.h > p.y and self.player.y + self.player.h < p.y + p.h + 12):
                    if p.type == Platform.CLOUD and p.used:
                        continue
                    if p.type == Platform.SPRING:
                        self.player.vy = -(18 + extra)
                    else:
                        self.player.vy = -(base_jump + extra)
                    # horizontal impulse on landing to improve side reach
                    horiz_impulse = 2.0 + (extra * 0.12)
                    if self.left:
                        self.player.vx += -horiz_impulse
                    elif self.right:
                        self.player.vx += horiz_impulse
                    if p.type == Platform.CLOUD:
                        p.used = True
                    break

        # enemies: update physics with dt (no camera scroll yet)
        for e in list(self.enemies):
            e.update(dt, 0)
            # collision check (same)
            if e.visible:
                ex1,ey1,ex2,ey2 = e.rect()
                px1,py1,px2,py2 = self.player.rect()
                if not (px2 < ex1 or px1 > ex2 or py2 < ey1 or py1 > ey2):
                    if self.player.vy > 0 and (py2 - ey1) < 20:
                        self.player.vy = -12
                        e.visible = False
                    else:
                        self.game_over()
                        return

        # scroll
        scroll = 0
        threshold = HEIGHT * 0.4
        if self.player.y < threshold:
            scroll = int(threshold - self.player.y)
            self.player.y += scroll
            self.score += scroll

        # move objects and apply camera scroll
        for p in list(self.platforms):
            p.update(scroll)
            if p.y > HEIGHT and not getattr(p, "is_ground", False):
                try:
                    idx = self.platforms.index(p)
                    self.platforms.remove(p)
                    # remove its canvas id
                    if idx < len(self.platform_ids):
                        iid = self.platform_ids.pop(idx)
                        try: self.canvas.delete(iid)
                        except: pass
                except ValueError:
                    pass

        for e in list(self.enemies):
            # apply camera scroll
            e.update(0, scroll)
            if e.y > HEIGHT+100 or e.x < -200 or e.x > WIDTH+200:
                try:
                    idx = self.enemies.index(e)
                    self.enemies.remove(e)
                    if idx < len(self.enemy_ids):
                        iid = self.enemy_ids.pop(idx)
                        try: self.canvas.delete(iid)
                        except: pass
                except ValueError:
                    pass

        for c in list(self.coins):
            c.update(dt, scroll)
            if c.y > HEIGHT+50:
                try:
                    idx = self.coins.index(c)
                    self.coins.remove(c)
                    if idx < len(self.coin_ids):
                        iid = self.coin_ids.pop(idx)
                        try: self.canvas.delete(iid)
                        except: pass
                except ValueError:
                    pass

        # compute jump params for reach calculation
        g = 0.5
        v = base_jump + extra
        total_air_frames = int((2 * v) / g) if g > 0 else 1
        horiz_speed = 5.0
        max_horiz = horiz_speed * total_air_frames * 0.9

        # spawn new platforms (limit enemy spawn)
        if self.score < 250:
            max_enemies = 1
        else:
            max_enemies = 2 + ((self.score - 250) // 150)
        while len(self.platforms) < 8:
            top_y = min([p.y for p in self.platforms]) if self.platforms else HEIGHT
            max_jump = (v * v) / (2 * g)
            max_gap = max(60, min(int(max_jump * 0.8), 180))
            ny = top_y - random.randint(60, max_gap)
            ref_x = self.player.x if self.platforms == [] else min(self.platforms, key=lambda P: P.y).x
            min_x = int(ref_x - max_horiz)
            max_x = int(ref_x + max_horiz)
            min_x = clamp(min_x, 0, WIDTH - 40)
            max_x = clamp(max_x, 40, WIDTH)
            if min_x >= max_x:
                px = clamp(int(ref_x), 0, WIDTH-80)
            else:
                px = random.randint(min_x, max_x - 40)
            ptype = Platform.NORMAL
            r = random.random()
            if r < 0.12:
                ptype = Platform.SPRING
            elif r < 0.22:
                ptype = Platform.CLOUD
            p = Platform(px, ny, ptype=ptype)
            self.platforms.append(p)
            # create canvas id immediately
            iid = self.canvas.create_rectangle(p.x, p.y, p.x+p.w, p.y+p.h, fill=("#ffffff" if p.type==Platform.CLOUD else "#6ab04c"), outline="", tags="entities")
            self.platform_ids.append(iid)
            # spawn coin on platform
            if random.random() < 0.35:
                c = Coin(p.x + p.w//2, p.y - 18)
                self.coins.append(c)
                ciid = self.canvas.create_oval(c.x-c.r, c.y-c.r, c.x+c.r, c.y+c.r, fill="#ffd700", outline="", tags="entities")
                self.coin_ids.append(ciid)
            # enemy spawn limited
            base_enemy_chance = 0.06 + (0.12 if self.score >= 500 else 0.0)
            if random.random() < base_enemy_chance and len(self.enemies) < max_enemies:
                max_type = clamp(int(self.score / 500), 0, 4)
                et = random.randint(0, max_type)
                e = Enemy(p.x + random.randint(-10,60), p.y - 60, et)
                self.enemies.append(e)
                eid = self.canvas.create_rectangle(e.x, e.y, e.x+e.w, e.y+e.h, fill="#e74c3c", outline="", tags="entities")
                self.enemy_ids.append(eid)

        # roaming spawn scaled and limited
        roam_chance = min(0.02, 0.004 + (self.score / 8000.0))
        if random.random() < roam_chance and len(self.enemies) < max_enemies:
            x = random.randint(0, WIDTH-40)
            y = random.randint(-100, HEIGHT//2)
            max_type = clamp(int(self.score / 500), 0, 4)
            etype = random.randint(0, max_type)
            e = Enemy(x, y, etype)
            self.enemies.append(e)
            self.enemy_ids.append(self.canvas.create_rectangle(e.x, e.y, e.x+e.w, e.y+e.h, fill="#e74c3c", outline="", tags="entities"))

        # update canvas items' positions/colors
        self._update_canvas_items()

        # schedule next frame using consistent small interval
        self.root.after(int(1000 / TARGET_FPS), self.loop)

    def toggle_pause(self):
        self.paused = not self.paused
    def restart(self):
        """Restart the current run immediately."""
        # Remove overlay tag binding (do not call global unbind)
        try:
            self.canvas.tag_unbind("overlay", "<Button-1>")
        except Exception:
            pass
        # Re-initialize run state by starting a new game
        self.start_game()
    def gameover_click(self, ev):
        """Click on game over overlay -> go back to main menu."""
        # remove overlay tag binding
        try:
            self.canvas.tag_unbind("overlay", "<Button-1>")
        except Exception:
            pass
        self.init_menu()

    def game_over(self):
        # show game over overlay and offer restart or return to menu
        try:
            self.canvas.delete("overlay")
        except Exception:
            pass
        # overlay background/text (tagged "overlay")
        self.canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="black", stipple="gray25", tags="overlay")
        self.canvas.create_text(WIDTH//2, HEIGHT//2 - 20, text="Game Over", font=("Arial",28), fill="white", tags="overlay")
        self.canvas.create_text(WIDTH//2, HEIGHT//2 + 10, text="Press R to Restart", font=("Arial",16), fill="white", tags="overlay")
        self.canvas.create_text(WIDTH//2, HEIGHT//2 + 36, text="Click to return to Menu", font=("Arial",12), fill="white", tags="overlay")
        # stop game loop updates by setting menu state (loop returns early)
        self.menu = True
        # bind click on overlay tag to return to menu (tag_bind preferred)
        try:
            self.canvas.tag_bind("overlay", "<Button-1>", self.gameover_click)
        except Exception:
            # fallback to widget bind
            try:
                self.canvas.bind("<Button-1>", self.gameover_click)
            except Exception:
                pass
        # Save progress
        save_game(self.save)
    def on_close(self):
        save_game(self.save)
        self.root.destroy()
    def run(self):
        self.root.mainloop()

if __name__=="__main__":
    Game().run()
