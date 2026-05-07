import json
import os

SAVE_FILE = "save.json"


class SaveManager:
    """Manages game save data."""
    
    @staticmethod
    def load():
        """Load save data from file."""
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r") as f:
                    return json.load(f)
            except:
                return SaveManager._default_save()
        return SaveManager._default_save()
    
    @staticmethod
    def save(save_data):
        """Save game data to file."""
        with open(SAVE_FILE, "w") as f:
            json.dump(save_data, f)
    
    @staticmethod
    def _default_save():
        """Return default save data."""
        return {
            "best_score": 0,
            "lifetime_coins": 0,
            "selected_skin": 0,
            "unlocked_skins": [0]
        }
