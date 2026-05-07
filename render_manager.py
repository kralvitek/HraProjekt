from math import sin
from utils import rgb
from constants import SKINS, WIDTH, HEIGHT, BIOME_THRESHOLDS

class RenderManager:
    """Handles all canvas rendering."""
    
    def __init__(self, game):
        self.game = game
    
    def get_biome(self, score):
        """Get biome info based on score."""
        for i in range(len(BIOME_THRESHOLDS) - 1, -1, -1):
            if score >= BIOME_THRESHOLDS[i]["score"]:
                return BIOME_THRESHOLDS[i]
        return BIOME_THRESHOLDS[0]
    
    def draw_menu(self):
        """Draw main menu."""
        canvas = self.game.canvas
        canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#1e272e", outline="")
        canvas.create_text(WIDTH//2, 80, text="Pou Sky Jump", font=("Arial", 36), fill="white")
        
        button_data = [
            ("Start Game", 180, "btn_start"),
            ("Skins", 250, "btn_skins"),
            ("Quit", 320, "btn_quit"),
        ]
        
        for text, y, tag in button_data:
            x1, x2 = WIDTH//2 - 100, WIDTH//2 + 100
            canvas.create_rectangle(x1, y, x2, y+50, fill="#44bd32", outline="", tags=(tag, "menu_btn"))
            canvas.create_text((x1+x2)//2, y+25, text=text, font=("Arial", 16), fill="white", tags=(tag, "menu_btn"))
            canvas.tag_bind(tag, "<Button-1>", self.game.on_menu_click)
        
        canvas.create_text(WIDTH//2, 410, text=f"Best Score: {self.game.save.get('best_score', 0)}", 
                          fill="white", font=("Arial", 14), tags="menu_hud")
        canvas.create_text(WIDTH//2, 430, text=f"Lifetime Coins: {self.game.save.get('lifetime_coins', 0)}", 
                          fill="#ffd700", font=("Arial", 14), tags="menu_hud")
    
    def draw_background(self, score=0):
        """Draw background based on biome."""
        canvas = self.game.canvas
        canvas.delete("bg")
        biome = self.get_biome(score)
        canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=biome["bg_color"], outline="", tags="bg")
        canvas.tag_lower("bg")
    
    def draw_game_over(self, game):
        """Draw game over screen."""
        canvas = game.canvas
        canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="black", stipple="gray25", tags=("overlay", "overlay_bg"))
        canvas.create_text(WIDTH//2, HEIGHT//2 - 80, text="Game Over", font=("Arial", 28), fill="white", tags="overlay")
        canvas.create_text(WIDTH//2, HEIGHT//2 - 40, text=f"Height: {int(game.score)}", 
                          font=("Arial", 16), fill="white", tags="overlay")
        
        revive_costs = [25, 100, 250]
        if game.revive_count < len(revive_costs):
            cost = revive_costs[game.revive_count]
            if game.save.get("lifetime_coins", 0) >= cost:
                x1, x2 = WIDTH//2 - 100, WIDTH//2 + 100
                canvas.create_rectangle(x1, HEIGHT//2, x2, HEIGHT//2+45, fill="#f1c40f", 
                                       tags=("overlay", "btn_revive"))
                canvas.create_text((x1+x2)//2, HEIGHT//2+22, text=f"Revive ({cost} coins)", 
                                  font=("Arial", 16), fill="black", tags=("overlay", "btn_revive"))
                canvas.tag_bind("btn_revive", "<Button-1>", game.on_revive_click)
        
        canvas.create_text(WIDTH//2, HEIGHT//2 + 80, text="Press R to Restart", font=("Arial", 16), fill="white", tags="overlay")
        canvas.create_text(WIDTH//2, HEIGHT//2 + 110, text="Click to return to Menu", font=("Arial", 12), fill="white", tags="overlay")
        canvas.tag_bind("overlay_bg", "<Button-1>", game.on_game_over_click)
    
    def create_canvas_items(self, game):
        """Create initial canvas items for all entities."""
        canvas = game.canvas
        
        # Platforms
        for p in game.platforms:
            iid = canvas.create_rectangle(p.x, p.y, p.x+p.w, p.y+p.h, fill="#795548", outline="", tags="entities")
            game.platform_ids.append(iid)
        
        # Coins
        for c in game.coins:
            iid = canvas.create_oval(c.x-c.r, c.y-c.r, c.x+c.r, c.y+c.r, fill="#ffd700", outline="", tags="entities")
            game.coin_ids.append(iid)
        
        # Enemies
        for e in game.enemies:
            if e.visible:
                iid = canvas.create_rectangle(e.x, e.y, e.x+e.w, e.y+e.h, fill=e.color, outline="", tags="entities")
                game.enemy_ids.append(iid)
        
        # Player
        color = rgb(SKINS[game.player.skin]["color"]) if 0 <= game.player.skin < len(SKINS) else rgb((160, 100, 200))
        game.player_id = canvas.create_oval(game.player.x, game.player.y, game.player.x+game.player.w, 
                                            game.player.y+game.player.h, fill=color, outline="", tags="entities")
        
        # HUD
        game.hud_ids["height"] = canvas.create_text(10, 10, anchor="nw", text=f"Height: {int(game.score)}", 
                                                     fill="white", font=("Arial", 12), tags="entities")
        game.hud_ids["coins"] = canvas.create_text(10, 30, anchor="nw", text=f"Coins: {game.coin_count}", 
                                                    fill="#ffd700", font=("Arial", 12), tags="entities")
    
    def update_canvas_items(self, game):
        """Update canvas item positions and colors."""
        canvas = game.canvas
        canvas.delete("visual_extra")
        canvas.tag_lower("bg")
        
        # Update platforms
        for iid, p in zip(game.platform_ids, game.platforms):
            canvas.coords(iid, p.x, p.y, p.x+p.w, p.y+p.h)
            self._update_platform_color(canvas, iid, p, game.score)
            
            if p.type == 1 and p.used:
                canvas.itemconfigure(iid, state='hidden')
            else:
                canvas.itemconfigure(iid, state='normal')
            
            if p.type == 2:
                canvas.create_rectangle(p.x+p.w//2-20, p.y-10, p.x+p.w//2+20, p.y, 
                                       fill="#f1c40f", outline="", tags=("entities", "visual_extra"))
        
        # Update coins - synchronize list and canvas
        while len(game.coin_ids) < len(game.coins):
            c = game.coins[len(game.coin_ids)]
            iid = canvas.create_oval(c.x-c.r, c.y-c.r, c.x+c.r, c.y+c.r, fill="#ffd700", outline="", tags="entities")
            game.coin_ids.append(iid)
        
        while len(game.coin_ids) > len(game.coins):
            iid = game.coin_ids.pop()
            try:
                canvas.delete(iid)
            except:
                pass
        
        for iid, c in zip(game.coin_ids, game.coins):
            bob = sin(c.phase) * 4.0
            canvas.coords(iid, c.x-c.r, c.y-c.r + bob, c.x+c.r, c.y+c.r + bob)
        
        # Update enemies
        for iid in game.enemy_ids:
            try:
                canvas.delete(iid)
            except:
                pass
        game.enemy_ids.clear()
        
        for e in game.enemies:
            if e.visible:
                iid = canvas.create_rectangle(e.x, e.y, e.x+e.w, e.y+e.h, fill=e.color, outline="", tags="entities")
                game.enemy_ids.append(iid)
        
        # Update player
        if game.player_id:
            canvas.coords(game.player_id, game.player.x, game.player.y, 
                         game.player.x+game.player.w, game.player.y+game.player.h)
            color = rgb(SKINS[game.player.skin]["color"]) if 0 <= game.player.skin < len(SKINS) else rgb((160, 100, 200))
            canvas.itemconfig(game.player_id, fill=color)
        
        # Update HUD
        canvas.itemconfig(game.hud_ids["height"], text=f"Height: {int(game.score)}")
        canvas.itemconfig(game.hud_ids["coins"], text=f"Coins: {game.coin_count}")
    
    def _update_platform_color(self, canvas, iid, p, score):
        """Update platform color based on type and biome."""
        if p.type == 1:
            col = "#ffffff"
        elif score < 7500:
            col = "#795548"
        elif score < 17500:
            col = "#1b3022"
        else:
            col = "#7f8c8d"
        canvas.itemconfig(iid, fill=col)