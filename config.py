# ---------- CONFIG ----------
SCREEN_W, SCREEN_H = 1200, 720
CELL = 18
GRID_W, GRID_H = 140, 90
WORLD_W, WORLD_H = GRID_W * CELL, GRID_H * CELL
FPS = 60
DATA_FILE = "snake_battle_highscore.json"

BASE_STEP = 0.09
BOOST_MULT = 0.42
BOOST_COST_PER_SEC = 1.8

COL_BG_TOP = (12, 14, 28)
COL_BG_BOT = (22, 10, 40)
COL_UI = (230, 230, 230)

FRUIT_TYPES = {
    'normal': {'col': (255, 120, 100), 'grow': 1, 'score': 5, 'rarity': 0.65},
    'fruit': {'col': (255, 200, 80), 'grow': 2, 'score': 10, 'rarity': 0.18},
    'mega': {'col': (80, 200, 255), 'grow': 5, 'score': 30, 'rarity': 0.03},
    'boost': {'col': (180, 120, 255), 'grow': 0, 'score': 0, 'rarity': 0.06},
    'rare': {'col': (120, 255, 140), 'grow': 3, 'score': 18, 'rarity': 0.08}
}
