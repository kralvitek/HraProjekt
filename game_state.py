from abc import ABC, abstractmethod

class GameState(ABC):
    """Base class for game states (Menu, Playing, GameOver)."""
    
    def __init__(self, game):
        self.game = game
    
    @abstractmethod
    def enter(self):
        """Called when entering this state."""
        pass
    
    @abstractmethod
    def exit(self):
        """Called when leaving this state."""
        pass
    
    @abstractmethod
    def handle_event(self, event):
        """Handle input events."""
        pass
    
    @abstractmethod
    def update(self, dt):
        """Update state logic."""
        pass
    
    @abstractmethod
    def render(self):
        """Render state to canvas."""
        pass


class MenuState(GameState):
    """Main menu state."""
    
    def enter(self):
        self.game.canvas.delete("all")
        self.game.render_manager.draw_menu()
    
    def exit(self):
        pass
    
    def handle_event(self, event):
        pass
    
    def update(self, dt):
        pass
    
    def render(self):
        pass


class PlayingState(GameState):
    """Active gameplay state."""
    
    def enter(self):
        self.game.canvas.delete("all")
        self.game.render_manager.draw_background(self.game.score)
        self.game.render_manager.create_canvas_items()
    
    def exit(self):
        pass
    
    def handle_event(self, event):
        pass
    
    def update(self, dt):
        pass
    
    def render(self):
        self.game.render_manager.update_canvas_items()


class GameOverState(GameState):
    """Game over state."""
    
    def enter(self):
        self.game.render_manager.draw_game_over()
    
    def exit(self):
        pass
    
    def handle_event(self, event):
        pass
    
    def update(self, dt):
        pass
    
    def render(self):
        pass
