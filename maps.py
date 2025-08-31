from util import clamp



# ---------- CAMERA ----------
class Camera:
    def __init__(self, w, h, world_w, world_h):
        self.w, self.h = w, h
        self.world_w, self.world_h = world_w, world_h
        self.x = 0
        self.y = 0

    def follow(self, px, py):
        self.x = clamp(px - self.w//2, 0, self.world_w - self.w)
        self.y = clamp(py - self.h//2, 0, self.world_h - self.h)

    def world_to_screen(self, wx, wy):
        return wx - self.x, wy - self.y