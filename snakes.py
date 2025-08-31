from typing import List, Tuple, Set, Dict
from config import GRID_H, GRID_W

# ---------- SNAKE ----------
class Snake:
    def __init__(self, cells: List[Tuple[int, int]], color=(200,255,200), name='CPU'):
        self.cells = list(cells)
        self.dir = (1,0)
        self.next_dir = (1,0)
        self.grow = 0
        self.alive = True
        self.color = color
        self.name = name
        self.boosting = False
        self.boost_meter = 0.0
        self.score = 0

    def set_dir(self, d):
        # ignore reverse inputs
        if d[0] == -self.dir[0] and d[1] == -self.dir[1]:
            return
        self.next_dir = d

    def step(self, wrap=False):
        if not self.alive:
            return self.cells[0]
        # commit next direction
        self.dir = self.next_dir
        hx, hy = self.cells[0]
        nx = hx + self.dir[0]
        ny = hy + self.dir[1]
        if wrap:
            nx %= GRID_W
            ny %= GRID_H
        else:
            if nx < 0 or ny < 0 or nx >= GRID_W or ny >= GRID_H:
                self.alive = False
                return (hx,hy)
        new_head = (nx, ny)
        # check immediate self-collision (excluding tail if it will move out)
        tail = self.cells[-1]
        if new_head in self.cells and new_head != tail:
            self.alive = False
            return new_head
        # insert head
        self.cells.insert(0, new_head)
        if self.grow > 0:
            self.grow -= 1
        else:
            self.cells.pop()
        return new_head

    def shrink_segments(self, count):
        for _ in range(count):
            if len(self.cells) <= 2:
                self.alive = False
                break
            self.cells.pop()

    def length(self):
        return len(self.cells)