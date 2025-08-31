import pygame, random, math

# ---------- PARTICLES ----------
class Particle:
    def __init__(self, x, y, color):
        ang = random.random() * math.tau
        spd = random.uniform(40, 300)
        self.vx = math.cos(ang) * spd
        self.vy = math.sin(ang) * spd
        self.x = x
        self.y = y
        self.life = random.uniform(0.3, 0.9)
        self.size = random.uniform(2, 5)
        self.col = color

    def update(self, dt):
        self.life -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 220 * dt

    def draw(self, surf):
        if self.life <= 0:
            return
        a = int(255 * (self.life / 0.9))
        s = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.col, a), (int(self.size), int(self.size)), int(self.size))
        surf.blit(s, (self.x - self.size, self.y - self.size))