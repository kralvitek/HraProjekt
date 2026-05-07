import random
from src.constants import WIDTH, HEIGHT, BIOME_THRESHOLDS
from src.utils import clamp
from src.entities.player import Player
from src.entities.platform import Platform
from src.entities.enemy import Enemy
from src.entities.coin import Coin


class EntityManager:
    """Manages all game entities."""
    
    def __init__(self, game):
        self.game = game
    
    def init_game(self):
        """Initialize game entities."""
        self.game.player = Player(WIDTH//2-22, HEIGHT - 44, skin=self.game.selected_skin)
        self.game.platforms = []
        self.game.enemies = []
        self.game.coins = []
        self.game.score = 0
        self.game.coin_count = 0
        self.game.revive_count = 0
        
        self.game.platform_ids = []
        self.game.enemy_ids = []
        self.game.coin_ids = []
        self.game.player_id = None
        self.game.hud_ids = {"height": None, "coins": None}
        
        self._spawn_initial_platforms()
    
    def _spawn_initial_platforms(self):
        """Spawn initial platforms."""
        initial_gap = 108
        for i in range(8):
            x = random.randint(0, WIDTH-100)
            y = HEIGHT - (i+1) * initial_gap
            ptype = Platform.NORMAL
            if random.random() < 0.12:
                ptype = Platform.CLOUD
            elif random.random() < 0.15:
                ptype = Platform.SPRING
            self.game.platforms.append(Platform(x, y, ptype=ptype))
        
        self.game.platforms.append(Platform(0, HEIGHT - 10, w=WIDTH, h=10, ptype=Platform.NORMAL, is_ground=True))
    
    def update_entities(self, dt):
        """Update all entities."""
        for e in list(self.game.enemies):
            e.update(dt, 0, player=self.game.player)
        
        for c in list(self.game.coins):
            c.update(dt, 0)
    
    def scroll_camera(self):
        """Handle camera scroll."""
        scroll = 0
        threshold = HEIGHT * 0.4
        if self.game.player.y < threshold:
            scroll = int(threshold - self.game.player.y)
            self.game.player.y += scroll
            old_score = self.game.score
            self.game.score += scroll
            
            if self._check_biome_change(old_score):
                self.game.render_manager.draw_background(self.game.score)
        
        # Apply scroll to all entities
        for p in self.game.platforms:
            p.update(scroll)
        for e in self.game.enemies:
            e.update(0, scroll, player=self.game.player)
        for c in self.game.coins:
            c.update(0, scroll)
        
        self._cleanup_offscreen()
    
    def _check_biome_change(self, old_score):
        """Check if biome changed."""
        for threshold in BIOME_THRESHOLDS[1:]:
            if old_score < threshold["score"] <= self.game.score:
                return True
        return False
    
    def _cleanup_offscreen(self):
        """Remove off-screen entities."""
        self.game.platforms = [p for p in self.game.platforms if (p.y <= HEIGHT or getattr(p, "is_ground", False))]
        self.game.enemies = [e for e in self.game.enemies if (e.y <= HEIGHT+100 and -200 <= e.x <= WIDTH+200)]
        self.game.coins = [c for c in self.game.coins if c.y <= HEIGHT+50]
    
    def spawn_entities(self):
        """Spawn new platforms and enemies."""
        if self.game.score < 250:
            max_enemies = 3
        else:
            max_enemies = 4 + ((self.game.score - 250) // 150)
        
        while len(self.game.platforms) < 8:
            top_y = min([p.y for p in self.game.platforms]) if self.game.platforms else HEIGHT
            g = 0.5
            v = 12.0 + min(self.game.score / 300.0, 8.0)
            max_jump = (v * v) / (2 * g)
            max_gap = max(60, min(int(max_jump * 0.8), 180))
            ny = top_y - random.randint(60, max_gap)
            
            ref_x = self.game.player.x if not self.game.platforms else min(self.game.platforms, key=lambda P: P.y).x
            horiz_speed = 5.0
            total_air_frames = int((2 * v) / g) if g > 0 else 1
            max_horiz = horiz_speed * total_air_frames * 0.9
            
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
            
            if self.game.score < 7500:
                cloud_chance, spring_chance = 0.10, 0.13
                base_enemy_chance = 0.08
            elif self.game.score < 17500:
                cloud_chance, spring_chance = 0.25, 0.28
                base_enemy_chance = 0.15
            else:
                cloud_chance, spring_chance = 0.50, 0.53
                base_enemy_chance = 0.20

            if r < cloud_chance:
                ptype = Platform.CLOUD
            elif r < spring_chance:
                ptype = Platform.SPRING

            p = Platform(px, ny, ptype=ptype)
            self.game.platforms.append(p)
            iid = self.game.canvas.create_rectangle(p.x, p.y, p.x+p.w, p.y+p.h, fill="#795548", outline="", tags="entities")
            self.game.platform_ids.append(iid)
            
            if random.random() < 0.35:
                c = Coin(p.x + p.w//2, p.y - 18)
                self.game.coins.append(c)
                ciid = self.game.canvas.create_oval(c.x-c.r, c.y-c.r, c.x+c.r, c.y+c.r, fill="#ffd700", outline="", tags="entities")
                self.game.coin_ids.append(ciid)
            
            if random.random() < base_enemy_chance and len(self.game.enemies) < max_enemies:
                platform_center = p.x + p.w // 2
                distance_from_player = abs(platform_center - self.game.player.x)
                
                if distance_from_player > 100:
                    etype = None
                    if p.type == Platform.CLOUD:
                        if self.game.score >= 7500:
                            etype = 1
                    else:
                        etype = 0
                    
                    if etype is not None:
                        spawn_w = 24 if etype == 1 else 36
                        e = Enemy(p.x + random.randint(0, max(0, p.w - spawn_w)), p.y - spawn_w, etype, platform_x_range=(p.x, p.x+p.w))
                        self.game.enemies.append(e)
                        iid = self.game.canvas.create_rectangle(e.x, e.y, e.x+e.w, e.y+e.h, fill=e.color, outline="", tags="entities")
                        self.game.enemy_ids.append(iid)
