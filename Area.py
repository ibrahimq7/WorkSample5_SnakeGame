from typing import List, Tuple, Set, Dict
from config import *
import random
from util import rand_fruit_type


# ---------- WORLD ----------
class World:
    def __init__(self):
        self.fruits: List[Tuple[Tuple[int,int], str]] = []

    def spawn_random(self, occupied: Set[Tuple[int,int]]):
        while len(self.fruits) < 90:
            x = random.randint(2, GRID_W-3)
            y = random.randint(2, GRID_H-3)
            if (x,y) in occupied:
                continue
            t = rand_fruit_type()
            self.fruits.append(((x,y), t))

    def remove_at(self, pos: Tuple[int,int]):
        for i, (p,t) in enumerate(self.fruits):
            if p == pos:
                self.fruits.pop(i)
                return t
        return None