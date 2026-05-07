"""Main Game class - orchestrates all systems"""
import tkinter as tk
import time

from src.constants import WIDTH, HEIGHT, FPS
from src.managers.input_manager import InputManager
from src.managers.render_manager import RenderManager
from src.managers.collision_manager import CollisionManager
from src.managers.entity_manager import EntityManager
from src.managers.save_manager import SaveManager
from src.entities.player import Player


class Game:
    """Main game controller - orchestrates all game systems."""
    
    def __init__(self):
        print("Initializing Game...")
        self.root = tk.Tk()
        self.root.title("Pou Sky Jump")
        self.canvas = tk.Canvas(self.root, width=WIDTH, height=HEIGHT, bg="#87ceeb")
        self.canvas.pack()
        
        # Managers
        self.save_manager = SaveManager()
        self.save = self.save_manager.load()
        
        # Game state
        self.selected_skin = self.save.get("selected_skin", 0)
        self.score = 0
        self.coin_count = 0
        self.paused = False
        self.in_menu = True
        self.revive_count = 0
        self.last_time = None
        self.loop_id = None
        
        # Game objects
        self.player = None
        self.platforms = []
        self.enemies = []
        self.coins = []
        
        # Canvas IDs
        self.platform_ids = []
        self.enemy_ids = []
        self.coin_ids = []
        self.player_id = None
        self.hud_ids = {"height": None, "coins": None}
        
        # Input state
        self.left = False
        self.right = False
        
        # Initialize managers
        self.input_manager = InputManager(self)
        self.render_manager = RenderManager(self)
        self.collision_manager = CollisionManager(self)
        self.entity_manager = EntityManager(self)
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.show_menu()
        print("Game initialized.")
    
    def show_menu(self):
        """Display main menu."""
        self.in_menu = True
        if self.loop_id:
            self.root.after_cancel(self.loop_id)
            self.loop_id = None
        self.canvas.delete("all")
        self.render_manager.draw_menu()
    
    def show_skins(self):
        """Display skin selection menu."""
        self.render_manager.draw_skins_menu()
    
    def select_skin(self, idx):
        """Select or buy a skin."""
        from src.constants import SKINS
        unlocked = self.save.get("unlocked_skins", [0])
        if idx in unlocked:
            self.selected_skin = idx
            self.save["selected_skin"] = idx
            self.save_manager.save(self.save)
        else:
            cost = SKINS[idx]["cost"]
            if self.save.get("lifetime_coins", 0) >= cost:
                self.save["lifetime_coins"] -= cost
                unlocked.append(idx)
                self.save["unlocked_skins"] = unlocked
                self.selected_skin = idx
                self.save["selected_skin"] = idx
                self.save_manager.save(self.save)
        self.show_skins()
    
    def start_game(self):
        """Initialize and start a new game run."""
        if self.loop_id:
            self.root.after_cancel(self.loop_id)
            self.loop_id = None
        
        self.canvas.delete("all")
        self.entity_manager.init_game()
        
        self.render_manager.draw_background(self.score)
        self.render_manager.create_canvas_items()
        
        self.in_menu = False
        self.last_time = time.time()
        self.loop()
    
    def toggle_pause(self):
        """Toggle pause state."""
        self.paused = not self.paused
    
    def restart(self):
        """Restart current game."""
        try:
            self.canvas.tag_unbind("overlay", "<Button-1>")
        except:
            pass
        self.start_game()
    
    def game_over(self):
        """Handle game over state."""
        if self.loop_id:
            self.root.after_cancel(self.loop_id)
            self.loop_id = None
        
        if self.score > self.save.get("best_score", 0):
            self.save["best_score"] = int(self.score)
        
        self.canvas.delete("overlay")
        self.render_manager.draw_game_over()
        self.in_menu = True
        self.save_manager.save(self.save)
    
    def loop(self):
        """Main game loop."""
        if self.in_menu:
            return
        
        if self.paused:
            self.loop_id = self.root.after(int(1000 / FPS), self.loop)
            return
        
        now = time.time()
        dt = ((now - self.last_time) * 1000.0) if self.last_time else (1000.0 / FPS)
        self.last_time = now
        
        # Update player
        self.player.update(self.left, self.right)
        
        # Check collisions
        self.collision_manager.check_collisions()
        
        # Update entities
        self.entity_manager.update_entities(dt)
        
        # Camera and spawning
        self.entity_manager.scroll_camera()
        self.entity_manager.spawn_entities()
        
        # Render
        self.render_manager.update_canvas_items()
        
        # Check death
        if self.player.y > HEIGHT:
            self.game_over()
            return
        
        self.loop_id = self.root.after(int(1000 / FPS), self.loop)
    
    def on_close(self):
        """Handle window close."""
        if self.loop_id:
            self.root.after_cancel(self.loop_id)
        self.save_manager.save(self.save)
        self.root.destroy()
    
    def run(self):
        """Start the game."""
        print("Starting game loop...")
        self.root.mainloop()
        print("Game closed.")
