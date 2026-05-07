def rgb(color_tuple):
    """Convert RGB tuple to hex string."""
    r, g, b = color_tuple
    return f"#{r:02x}{g:02x}{b:02x}"


def clamp(value, min_val, max_val):
    """Clamp value between min and max."""
    return max(min_val, min(max_val, value))


class CollisionHelper:
    """Static utility class for collision detection."""
    
    @staticmethod
    def rect_intersect(rect1, rect2):
        """Check if two rects (x1,y1,x2,y2) intersect."""
        x1a, y1a, x2a, y2a = rect1
        x1b, y1b, x2b, y2b = rect2
        return not (x2a < x1b or x1a > x2b or y2a < y1b or y1a > y2b)
