class InputManager:
    """Manages input handling."""
    
    def __init__(self, game):
        self.game = game
        self._setup_input()
    
    def _setup_input(self):
        """Setup keyboard and mouse input handlers."""
        self.game.root.bind("<KeyPress-Left>", lambda e: setattr(self.game, 'left', True))
        self.game.root.bind("<KeyRelease-Left>", lambda e: setattr(self.game, 'left', False))
        self.game.root.bind("<KeyPress-Right>", lambda e: setattr(self.game, 'right', True))
        self.game.root.bind("<KeyRelease-Right>", lambda e: setattr(self.game, 'right', False))
        self.game.root.bind("<KeyPress-p>", lambda e: self.game.toggle_pause())
        self.game.root.bind("<KeyPress-r>", lambda e: self.game.restart())
        
        self.game.canvas.bind("<Button-1>", self.on_touch_start)
        self.game.canvas.bind("<B1-Motion>", self.on_touch_start)
        self.game.canvas.bind("<ButtonRelease-1>", self.on_touch_end)
    
    def on_touch_start(self, event):
        from src.constants import WIDTH
        if self.game.in_menu or self.game.paused:
            return
        if event.x < WIDTH / 2:
            self.game.left, self.game.right = True, False
        else:
            self.game.left, self.game.right = False, True
    
    def on_touch_end(self, event):
        self.game.left = self.game.right = False
