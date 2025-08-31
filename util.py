import random
import json
import os
from config import *


# ---------- UTIL ----------
def clamp(v, a, b):
    return max(a, min(b, v))


def save_highscore(score: int):
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump({'best': int(score)}, f)
    except Exception:
        pass


def load_highscore() -> int:
    try:
        if not os.path.exists(DATA_FILE):
            return 0
        with open(DATA_FILE, 'r') as f:
            return int(json.load(f).get('best', 0))
    except Exception:
        return 0


def rand_fruit_type():
    r = random.random()
    acc = 0.0
    for k, v in FRUIT_TYPES.items():
        acc += v['rarity']
        if r <= acc:
            return k
    return 'normal'
