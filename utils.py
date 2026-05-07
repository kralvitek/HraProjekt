import json
import os

SAVE_FILE = "save.json"

def load_save():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                return json.load(f)
        except:
            return {"best_score": 0, "lifetime_coins": 0, "selected_skin": 0, "unlocked_skins": [0]}
    return {"best_score": 0, "lifetime_coins": 0, "selected_skin": 0, "unlocked_skins": [0]}

def save_game(save_data):
    with open(SAVE_FILE, "w") as f:
        json.dump(save_data, f)

def rgb(color_tuple):
    r, g, b = color_tuple
    return f"#{r:02x}{g:02x}{b:02x}"

def clamp(value, min_val, max_val):
    return max(min_val, min(max_val, value))

def darker(color, factor=0.7):
    """Darken a hex color."""
    r = int(color[1:3], 16)
    g = int(color[3:5], 16)
    b = int(color[5:7], 16)
    return rgb((int(r*factor), int(g*factor), int(b*factor)))

class CollisionHelper:
    """Static utility class for collision detection."""
    
    @staticmethod
    def rect_intersect(rect1, rect2):
        """Check if two rects (x1,y1,x2,y2) intersect."""
        x1a, y1a, x2a, y2a = rect1
        x1b, y1b, x2b, y2b = rect2
        return not (x2a < x1b or x1a > x2b or y2a < y1b or y1a > y2b)
    
    @staticmethod
    def point_in_rect(point, rect):
        """Check if point (x,y) is in rect (x1,y1,x2,y2)."""
        x, y = point
        x1, y1, x2, y2 = rect
        return x1 <= x <= x2 and y1 <= y <= y2
