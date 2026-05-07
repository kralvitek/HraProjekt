"""
Pou Sky Jump - Render Manager
"""
from math import sin
from src.constants import SKINS, WIDTH, HEIGHT, BIOME_THRESHOLDS
from src.utils import rgb


class RenderManager:
    """Handles all canvas rendering."""
    
    def __init__(self, game):
        self.game = game
    
    def draw_menu(self):
        """Draw main menu."""
        canvas = self.game.canvas
        canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#1e272e", outline="")
        canvas.create_text(WIDTH//2, 80, text="Pou Sky Jump", font=("Arial", 36), fill="white")
        
        button_data = [
            ("Start Game", 180, "btn_start", self.game.start_game),
            ("Skins", 250, "btn_skins", self.game.show_skins),
            ("Quit", 320, "btn_quit", self.game.root.destroy),
        ]
        
        for text, y, tag, handler in button_data:
            x1, x2 = WIDTH//2 - 100, WIDTH//2 + 100
            canvas.create_rectangle(x1, y, x2, y+50, fill="#44bd32", outline="", tags=(tag, "menu_btn"))
            canvas.create_text((x1+x2)//2, y+25, text=text, font=("Arial", 16), fill="white", tags=(tag, "menu_btn"))
            canvas.tag_bind(tag, "<Button-1>", lambda e, h=handler: h())
        
        canvas.create_text(WIDTH//2, 410, text=f"Best Score: {self.game.save.get('best_score', 0)}", 
                          fill="white", font=("Arial", 14))
        canvas.create_text(WIDTH//2, 430, text=f"Lifetime Coins: {self.game.save.get('lifetime_coins', 0)}", 
                          fill="#ffd700", font=("Arial", 14))
    
    def draw_skins_menu(self):
        """Draw skin selection menu."""
        canvas = self.game.canvas
        canvas.delete("all")
        canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#1e272e", outline="")
        canvas.create_text(WIDTH//2, 50, text="Skins", font=("Arial", 28), fill="white")
        
        canvas.create_rectangle(20, 20, 100, 50, fill="#e74c3c", tags="btn_back")
        canvas.create_text(60, 35, text="Back", fill="white", tags="btn_back")
        canvas.tag_bind("btn_back", "<Button-1>", lambda e: self.game.show_menu())
        
        y = 120
        unlocked = self.game.save.get("unlocked_skins", [0])
        for i, skin in enumerate(SKINS):
            color = rgb(skin["color"])
            outline = "white" if self.game.selected_skin == i else ""
            canvas.create_rectangle(50, y, WIDTH-50, y+60, fill="#2f3542", outline=outline, width=2, 
                                   tags=(f"skin_{i}", "skin_btn"))
            canvas.create_oval(60, y+10, 100, y+50, fill=color, tags=(f"skin_{i}", "skin_btn"))
            canvas.create_text(110, y+30, anchor="w", text=skin["name"], fill="white", font=("Arial", 14), 
                              tags=(f"skin_{i}", "skin_btn"))
            status = "Selected" if self.game.selected_skin == i else ("Unlocked" if i in unlocked else f"Buy: {skin['cost']}")
            canvas.create_text(WIDTH-60, y+30, anchor="e", text=status, fill="#ffd700", tags=(f"skin_{i}", "skin_btn"))
            canvas.tag_bind(f"skin_{i}", "<Button-1>", lambda e, idx=i: self.game.select_skin(idx))
            y += 80
    
    def draw_background(self, score=0):
        """Draw background based on biome."""
        canvas = self.game.canvas
        canvas.delete("bg")
        
        biome_color = "#3d2b1f"
        for threshold in BIOME_THRESHOLDS:
            if score >= threshold["score"]:
                biome_color = threshold["bg_color"]
        
        canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=biome_color, outline="", tags="bg")
        canvas.tag_lower("bg")
    
    def create_canvas_items(self):
        """Create initial canvas items."""
        canvas = self.game.canvas
        
        for p in self.game.platforms:
            iid = canvas.create_rectangle(p.x, p.y, p.x+p.w, p.y+p.h, fill="#795548", outline="", tags="entities")
            self.game.platform_ids.append(iid)
        
        for c in self.game.coins:
            iid = canvas.create_oval(c.x-c.r, c.y-c.r, c.x+c.r, c.y+c.r, fill="#ffd700", outline="", tags="entities")
            self.game.coin_ids.append(iid)
        
        for e in self.game.enemies:
            if e.visible:
                iid = canvas.create_rectangle(e.x, e.y, e.x+e.w, e.y+e.h, fill=e.color, outline="", tags="entities")
                self.game.enemy_ids.append(iid)
        
        color = rgb(SKINS[self.game.player.skin]["color"]) if 0 <= self.game.player.skin < len(SKINS) else rgb((160, 100, 200))
        self.game.player_id = canvas.create_oval(self.game.player.x, self.game.player.y, 
                                                 self.game.player.x+self.game.player.w, self.game.player.y+self.game.player.h, 
                                                 fill=color, outline="", tags="entities")
        
        self.game.hud_ids["height"] = canvas.create_text(10, 10, anchor="nw", text=f"Height: {int(self.game.score)}", 
                                                         fill="white", font=("Arial", 12), tags="entities")
        self.game.hud_ids["coins"] = canvas.create_text(10, 30, anchor="nw", text=f"Coins: {self.game.coin_count}", 
                                                        fill="#ffd700", font=("Arial", 12), tags="entities")
    
    def update_canvas_items(self):
        """Update all canvas items."""
        canvas = self.game.canvas
        canvas.delete("visual_extra")
        canvas.tag_lower("bg")
        
        # Update platforms
        while len(self.game.platform_ids) < len(self.game.platforms):
            p = self.game.platforms[len(self.game.platform_ids)]
            iid = canvas.create_rectangle(p.x, p.y, p.x+p.w, p.y+p.h, fill="#795548", outline="", tags="entities")
            self.game.platform_ids.append(iid)
        
        while len(self.game.platform_ids) > len(self.game.platforms):
            iid = self.game.platform_ids.pop()
            try:
                canvas.delete(iid)
            except:
                pass
        
        for iid, p in zip(self.game.platform_ids, self.game.platforms):
            canvas.coords(iid, p.x, p.y, p.x+p.w, p.y+p.h)
            self._update_platform_color(canvas, iid, p)
            
            if p.type == 1 and p.used:
                canvas.itemconfigure(iid, state='hidden')
            else:
                canvas.itemconfigure(iid, state='normal')
            
            if p.type == 2:
                canvas.create_rectangle(p.x+p.w//2-20, p.y-10, p.x+p.w//2+20, p.y, 
                                       fill="#f1c40f", outline="", tags=("entities", "visual_extra"))
        
        # Update coins
        while len(self.game.coin_ids) < len(self.game.coins):
            c = self.game.coins[len(self.game.coin_ids)]
            iid = canvas.create_oval(c.x-c.r, c.y-c.r, c.x+c.r, c.y+c.r, fill="#ffd700", outline="", tags="entities")
            self.game.coin_ids.append(iid)
        
        while len(self.game.coin_ids) > len(self.game.coins):
            iid = self.game.coin_ids.pop()
            try:
                canvas.delete(iid)
            except:
                pass
        
        for iid, c in zip(self.game.coin_ids, self.game.coins):
            bob = sin(c.phase) * 4.0
            canvas.coords(iid, c.x-c.r, c.y-c.r + bob, c.x+c.r, c.y+c.r + bob)
        
        # Update enemies
        for iid in self.game.enemy_ids:
            try:
                canvas.delete(iid)
            except:
                pass
        self.game.enemy_ids.clear()
        
        for e in self.game.enemies:
            if e.visible:
                iid = canvas.create_rectangle(e.x, e.y, e.x+e.w, e.y+e.h, fill=e.color, outline="", tags="entities")
                self.game.enemy_ids.append(iid)
        
        # Update player
        if self.game.player_id:
            canvas.coords(self.game.player_id, self.game.player.x, self.game.player.y, 
                         self.game.player.x+self.game.player.w, self.game.player.y+self.game.player.h)
            color = rgb(SKINS[self.game.player.skin]["color"]) if 0 <= self.game.player.skin < len(SKINS) else rgb((160, 100, 200))
            canvas.itemconfig(self.game.player_id, fill=color)
        
        # Update HUD
        canvas.itemconfig(self.game.hud_ids["height"], text=f"Height: {int(self.game.score)}")
        canvas.itemconfig(self.game.hud_ids["coins"], text=f"Coins: {self.game.coin_count}")
    
    def _update_platform_color(self, canvas, iid, p):
        """Update platform color based on type and biome."""
        if p.type == 1:
            col = "#ffffff"
        elif self.game.score < 7500:
            col = "#795548"
        elif self.game.score < 17500:
            col = "#1b3022"
        else:
            col = "#7f8c8d"
        canvas.itemconfig(iid, fill=col)
    
    def draw_game_over(self):
        """Draw game over screen."""
        canvas = self.game.canvas
        canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="black", stipple="gray25", tags=("overlay", "overlay_bg"))
        canvas.create_text(WIDTH//2, HEIGHT//2 - 80, text="Game Over", font=("Arial", 28), fill="white", tags="overlay")
        canvas.create_text(WIDTH//2, HEIGHT//2 - 40, text=f"Height: {int(self.game.score)}", font=("Arial", 16), fill="white", tags="overlay")
        
        revive_costs = [25, 100, 250]
        if self.game.revive_count < len(revive_costs):
            cost = revive_costs[self.game.revive_count]
            if self.game.save.get("lifetime_coins", 0) >= cost:
                x1, x2 = WIDTH//2 - 100, WIDTH//2 + 100
                canvas.create_rectangle(x1, HEIGHT//2, x2, HEIGHT//2+45, fill="#f1c40f", tags=("overlay", "btn_revive"))
                canvas.create_text((x1+x2)//2, HEIGHT//2+22, text=f"Revive ({cost} coins)", font=("Arial", 16), fill="black", tags=("overlay", "btn_revive"))
                canvas.tag_bind("btn_revive", "<Button-1>", self._on_revive_click)
        
        canvas.create_text(WIDTH//2, HEIGHT//2 + 80, text="Press R to Restart", font=("Arial", 16), fill="white", tags="overlay")
        canvas.create_text(WIDTH//2, HEIGHT//2 + 110, text="Click to return to Menu", font=("Arial", 12), fill="white", tags="overlay")
        canvas.tag_bind("overlay_bg", "<Button-1>", lambda e: self.game.show_menu())
    
    def _on_revive_click(self, event):
        """Handle revive click."""
        revive_costs = [25, 100, 250]
        cost = revive_costs[self.game.revive_count]
        self.game.save["lifetime_coins"] -= cost
        self.game.revive_count += 1
        self.game.save_manager.save(self.game.save)
        
        self.game.canvas.delete("overlay")
        self.game.in_menu = False
        self.game.player.vy = -16
        self.game.player.y -= 20
        if self.game.player.y > HEIGHT - 50:
            self.game.player.y = HEIGHT - 150
        
        self.game.last_time = time.time()
        self.game.loop()