import os, json
SAVE_FILE = os.path.join(os.path.dirname(__file__), "save.json")

def load_save():
    try:
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("Invalid save format")
            if "lifetime_coins" not in data:
                data["lifetime_coins"] = 0
            if "unlocked_skins" not in data or not isinstance(data["unlocked_skins"], list):
                data["unlocked_skins"] = [0]
            return data
        else:
            data = {"lifetime_coins": 0, "unlocked_skins": [0]}
            save_game(data)
            return data
    except Exception:
        try:
            bad = SAVE_FILE + ".bak"
            if os.path.exists(SAVE_FILE):
                os.replace(SAVE_FILE, bad)
        except Exception:
            pass
        return {"lifetime_coins": 0, "unlocked_skins": [0]}

def save_game(data):
    try:
        dirpath = os.path.dirname(SAVE_FILE)
        if dirpath and not os.path.exists(dirpath):
            os.makedirs(dirpath, exist_ok=True)
        with open(SAVE_FILE, "w") as f:
            json.dump(data, f)
    except Exception:
        pass
