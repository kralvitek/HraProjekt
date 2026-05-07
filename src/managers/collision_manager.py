from src.utils import CollisionHelper


class CollisionManager:
    """Handles all collision detection and resolution."""
    
    def __init__(self, game):
        self.game = game
    
    def check_collisions(self):
        """Check all collisions."""
        self.check_coin_collisions()
        self.check_platform_collisions()
        result = self.check_enemy_collisions()
        if result == "game_over":
            self.game.game_over()
    
    def check_coin_collisions(self):
        """Check and process coin pickups."""
        player = self.game.player
        player_pickup_rect = player.get_pickup_rect()
        coins_to_remove = []
        
        for i, c in enumerate(self.game.coins):
            if CollisionHelper.rect_intersect(player_pickup_rect, c.rect()):
                coins_to_remove.append(i)
        
        for i in sorted(coins_to_remove, reverse=True):
            self.game.coins.pop(i)
            self.game.coin_count += 1
            self.game.save["lifetime_coins"] = self.game.save.get("lifetime_coins", 0) + 1
            self.game.save_manager.save(self.game.save)
    
    def check_platform_collisions(self):
        """Check platform landings."""
        player = self.game.player
        
        if player.vy > 0:
            for p in self.game.platforms:
                tolerance = 40 if p.type == 2 else 12
                if (player.x + player.w > p.x and player.x < p.x + p.w
                    and player.y + player.h > p.y and player.y + player.h < p.y + p.h + tolerance):
                    
                    if p.type == 1 and p.used:
                        continue
                    
                    extra = min(self.game.score / 300.0, 8.0)
                    base_jump = 12.0
                    
                    if p.type == 2:
                        player.vy = -(28 + extra)
                    else:
                        player.vy = -(base_jump + extra)
                    
                    horiz_impulse = 2.0 + (extra * 0.12)
                    if self.game.left:
                        player.vx += -horiz_impulse
                    elif self.game.right:
                        player.vx += horiz_impulse
                    
                    if p.type == 1:
                        p.used = True
                    break
    
    def check_enemy_collisions(self):
        """Check stomp and hit collisions with enemies."""
        player = self.game.player
        player_rect = player.rect()
        
        for e in list(self.game.enemies):
            if not e.visible:
                continue
            
            enemy_stomp_rect = e.get_stomp_rect()
            enemy_kill_rect = e.get_kill_rect()
            
            if (player.vy > 0 and CollisionHelper.rect_intersect(player_rect, enemy_stomp_rect)):
                player.vy = -12
                e.visible = False
                self.game.coin_count += 1
                self.game.save["lifetime_coins"] = self.game.save.get("lifetime_coins", 0) + 1
                self.game.save_manager.save(self.game.save)
                continue
            
            if CollisionHelper.rect_intersect(player_rect, enemy_kill_rect):
                return "game_over"
        
        return None
