import pygame, random
from constants import WIDTH, HEIGHT, FPS, SKINS
from utils import load_save, save_game
from biome import Biome, BIOME_CONFIG
from platform import Platform, PlatformType
from enemy import Enemy
from coin import Coin
from player import Player

pygame.font.init()
FONT = pygame.font.SysFont("Arial", 20)
BIGFONT = pygame.font.SysFont("Arial", 36)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Pou Sky Jump")
        self.clock = pygame.time.Clock()
        self.running = True
        self.playing = False
        self.paused = False
        self.save = load_save()
        self.selected_skin = 0
        self.player = Player(WIDTH//2 - 24, HEIGHT - 200, skin=self.selected_skin)
        self.platforms = []
        self.enemies = []
        self.coins = []
        self.score = 0
        self.biome = Biome.MEADOW
        self.spawn_initial()
        self.menu_state = "main"
        self.coin_count = 0

    def spawn_initial(self):
        self.platforms = []
        gap = HEIGHT // 10
        for i in range(10):
            x = random.randint(0, WIDTH - 80)
            y = HEIGHT - i * gap
            ptype = PlatformType.NORMAL
            if random.random() < 0.1:
                ptype = PlatformType.SPRING
            elif random.random() < 0.15:
                ptype = PlatformType.CLOUD
            self.platforms.append(Platform(x,y,ptype,self.biome))
        self.platforms.append(Platform(self.player.x, self.player.y + 120, PlatformType.NORMAL, self.biome))
        self.enemies = []
        self.coins = []

    def enemy_spawn_chance(self):
        base = 0.08
        if self.biome == Biome.SPACE:
            base += 0.05
        elif self.biome == Biome.HELL:
            base += 0.12
        return min(0.4, base + self.score / 5000.0)

    def update_biome(self):
        if self.score < 500:
            self.biome = Biome.MEADOW
        elif self.score < 1500:
            self.biome = Biome.SPACE
        else:
            self.biome = Biome.HELL
        for p in self.platforms:
            p.biome = self.biome
        for e in self.enemies:
            e.biome = self.biome

    def spawn_platform(self, y):
        x = random.randint(0, WIDTH - 80)
        r = random.random()
        if r < 0.7:
            ptype = PlatformType.NORMAL
        elif r < 0.85:
            ptype = PlatformType.CLOUD
        else:
            ptype = PlatformType.SPRING
        p = Platform(x,y,ptype,self.biome)
        if random.random() < 0.25:
            self.coins.append(Coin(x + 40, y - 20))
        if random.random() < self.enemy_spawn_chance():
            et = random.randint(0,4)
            self.enemies.append(Enemy(x + random.randint(-10,60), y - 60, et, self.biome))
        self.platforms.append(p)

    def run(self):
        while self.running:
            if self.menu_state != "play":
                self.menu_loop()
            else:
                self.game_loop()
        pygame.quit()

    def menu_loop(self):
        while self.menu_state != "play" and self.running:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False; return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.running = False; return
            mx, my = pygame.mouse.get_pos()
            mb = pygame.mouse.get_pressed()
            self.screen.fill((30,30,40))
            title = BIGFONT.render("Pou Sky Jump", True, (255,255,255))
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 60))
            start_rect = pygame.Rect(WIDTH//2 - 100,180,200,50)
            skins_rect = pygame.Rect(WIDTH//2 - 100,250,200,50)
            quit_rect = pygame.Rect(WIDTH//2 - 100,320,200,50)
            pygame.draw.rect(self.screen, (70,130,180), start_rect, border_radius=8)
            pygame.draw.rect(self.screen, (120,120,200), skins_rect, border_radius=8)
            pygame.draw.rect(self.screen, (200,60,60), quit_rect, border_radius=8)
            self.screen.blit(FONT.render("Start Game", True, (255,255,255)), (start_rect.x+40, start_rect.y+15))
            self.screen.blit(FONT.render("Skins", True, (255,255,255)), (skins_rect.x+80, skins_rect.y+15))
            self.screen.blit(FONT.render("Quit", True, (255,255,255)), (quit_rect.x+85, quit_rect.y+15))
            lc = FONT.render(f"Lifetime Coins: {self.save.get('lifetime_coins',0)}", True, (255,255,0))
            self.screen.blit(lc, (WIDTH//2 - lc.get_width()//2, 420))
            if mb[0]:
                if start_rect.collidepoint((mx,my)):
                    self.start_game(); return
                if skins_rect.collidepoint((mx,my)):
                    self.menu_state = "skins"
                if quit_rect.collidepoint((mx,my)):
                    self.running = False; return
            if self.menu_state == "skins":
                self.render_skins_menu(mx,my,mb)
            pygame.display.flip()

    def render_skins_menu(self, mx, my, mb):
        panel = pygame.Rect(40,140,WIDTH-80,HEIGHT-240)
        pygame.draw.rect(self.screen, (20,20,30), panel, border_radius=8)
        y = panel.y + 10
        self.screen.blit(BIGFONT.render("Skins", True, (255,255,255)), (panel.x + 10, y))
        y += 50
        for i, s in enumerate(SKINS):
            box = pygame.Rect(panel.x + 20 + i*160, y, 140, 160)
            pygame.draw.rect(self.screen, (50,50,60), box, border_radius=8)
            preview = pygame.Surface((80,80), pygame.SRCALPHA)
            pygame.draw.ellipse(preview, s["color"], (0,0,80,80))
            self.screen.blit(preview, (box.x + 30, box.y + 10))
            name = FONT.render(s["name"], True, (255,255,255))
            self.screen.blit(name, (box.x + 10, box.y + 100))
            cost = s["cost"]
            if i in self.save.get("unlocked_skins", []):
                status = FONT.render("Unlocked", True, (100,255,100))
            else:
                status = FONT.render(f"Cost: {cost}", True, (255,215,0))
            self.screen.blit(status, (box.x + 10, box.y + 124))
            if box.collidepoint((mx,my)) and mb[0]:
                unlocked = set(self.save.get("unlocked_skins", [0]))
                if i in unlocked:
                    self.selected_skin = i
                else:
                    if self.save.get("lifetime_coins",0) >= cost:
                        self.save["lifetime_coins"] = self.save.get("lifetime_coins",0) - cost
                        unlocked.add(i)
                        self.save["unlocked_skins"] = list(unlocked)
                        self.selected_skin = i
                        save_game(self.save)
                pygame.time.delay(200)

    def start_game(self):
        self.player = Player(WIDTH//2 - 24, HEIGHT - 200, skin=self.selected_skin)
        self.score = 0
        self.coin_count = 0
        self.spawn_initial()
        self.menu_state = "play"
        self.playing = True

    def game_loop(self):
        while self.playing and self.running:
            dt = self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.playing = False; self.running = False
                if event.type == pygame.KEYDOWN and (event.key == pygame.K_ESCAPE or event.key == pygame.K_p):
                    self.paused = not self.paused
            if self.paused:
                self.render_pause(); continue
            keys = pygame.key.get_pressed()
            self.update_biome()
            result = self.player.update(keys, self.platforms, self.enemies, self.coins, dt)
            if result is False:
                self.game_over(); return
            elif isinstance(result, list):
                collected = len(result)
                self.coin_count += collected
                self.save["lifetime_coins"] = self.save.get("lifetime_coins",0) + collected
                save_game(self.save)
            scroll_dy = 0
            threshold = HEIGHT * 0.4
            if self.player.y < threshold:
                scroll_dy = int(threshold - self.player.y)
                self.player.y += scroll_dy
                self.score += scroll_dy
            for p in list(self.platforms):
                p.update(scroll_dy)
                if p.y > HEIGHT:
                    self.platforms.remove(p)
            for e in list(self.enemies):
                e.update(dt, scroll_dy)
                if e.y > HEIGHT + 100 or e.x < -200 or e.x > WIDTH + 200:
                    try: self.enemies.remove(e)
                    except ValueError: pass
            for c in list(self.coins):
                c.update(scroll_dy)
                if c.y > HEIGHT + 50:
                    try: self.coins.remove(c)
                    except ValueError: pass
            while len(self.platforms) < 10:
                top_y = min([p.y for p in self.platforms]) if self.platforms else HEIGHT
                self.spawn_platform(top_y - random.randint(80,120))
            if random.random() < self.enemy_spawn_chance() * 0.02:
                x = random.randint(0, WIDTH-40)
                y = random.randint(-100, HEIGHT//2)
                et = random.randint(0,4)
                self.enemies.append(Enemy(x,y,et,self.biome))
            if self.player.y > HEIGHT:
                self.game_over(); return
            self.draw()

    def render_pause(self):
        while self.paused and self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.paused = False; self.playing = False; self.running = False
                if event.type == pygame.KEYDOWN and (event.key == pygame.K_ESCAPE or event.key == pygame.K_p):
                    self.paused = False
            self.draw()
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0,0,0,120))
            self.screen.blit(overlay, (0,0))
            txt = BIGFONT.render("Paused", True, (255,255,255))
            self.screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 30))
            hint = FONT.render("Press P or ESC to resume", True, (220,220,220))
            self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT//2 + 10))
            pygame.display.flip()
            self.clock.tick(10)

    def game_over(self):
        self.playing = False
        self.menu_state = "main"
        go_time = pygame.time.get_ticks()
        while pygame.time.get_ticks() - go_time < 1200:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False; return
            self.draw(game_over=True)
            pygame.display.flip()
            self.clock.tick(30)

    def draw(self, game_over=False):
        cfg = BIOME_CONFIG[self.biome]
        self.screen.fill(cfg["bg"])
        if self.biome == Biome.SPACE:
            for i in range(40):
                x = (i * 53) % WIDTH
                y = (i * 37) % HEIGHT
                pygame.draw.circle(self.screen, (255,255,255), (x,y), (i%3==0)+1)
        for p in self.platforms:
            p.draw(self.screen)
        for e in self.enemies:
            e.draw(self.screen)
        for c in self.coins:
            c.draw(self.screen)
        self.player.draw(self.screen)
        score_surf = FONT.render(f"Height: {int(self.score)}", True, (255,255,255))
        coins_surf = FONT.render(f"Coins: {self.coin_count}", True, (255,215,0))
        self.screen.blit(score_surf, (10,10))
        self.screen.blit(coins_surf, (10,34))
        skin_name = SKINS[self.selected_skin]["name"]
        skin_surf = FONT.render(f"Skin: {skin_name}", True, (200,200,200))
        self.screen.blit(skin_surf, (WIDTH - skin_surf.get_width() - 10, 10))
        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0,0,0,160))
            self.screen.blit(overlay, (0,0))
            txt = BIGFONT.render("Game Over", True, (255,255,255))
            self.screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 40))
            sub = FONT.render(f"Height reached: {int(self.score)}  Coins this run: {self.coin_count}", True, (200,200,200))
            self.screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 10))
        pygame.display.flip()
# (pokud se vám při spuštění objeví malé chyby, nahraďte tento soubor obsahem, který už máte v projektu — importy jsou nastavené na nové moduly)
