from snakes import Snake
from typing import List, Tuple, Set, Dict


# ---------- AI ----------
class AISnake(Snake):
    def __init__(self, cells, color, name='CPU'):
        super().__init__(cells, color, name)

    def decide(self, fruits: List[Tuple[Tuple[int,int], str]], snakes: List[Snake]):
        if not self.alive:
            return
        hx, hy = self.cells[0]
        # choose nearest fruit but prefer ones not adjacent to other snakes' heads
        best = None
        bestd = 999999
        for (fx,fy), t in fruits:
            d = abs(fx-hx) + abs(fy-hy)
            if d < bestd:
                bestd = d
                best = (fx,fy)
        if best:
            tx, ty = best
            dx = tx - hx
            dy = ty - hy
            if abs(dx) > abs(dy):
                nd = (1 if dx>0 else -1, 0)
            else:
                nd = (0, 1 if dy>0 else -1)
            # avoid reversing
            if nd[0] == -self.dir[0] and nd[1] == -self.dir[1]:
                if abs(dx) > abs(dy):
                    nd = (0, 1 if dy>=0 else -1)
                else:
                    nd = (1 if dx>=0 else -1, 0)
            self.set_dir(nd)
