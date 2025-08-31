import pygame, random
from config import *
from particles import *
from Area import *
from Bot import *
from maps import *
from util import *
from Design import trans


# ---------- GAME ----------
class Game(trans):
    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except Exception:
            pass
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption('Modern Snake — Battle (Fixed)')
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('Segoe UI', 18)
        self.big = pygame.font.SysFont('Segoe UI', 48, bold=True)

        self.camera = Camera(SCREEN_W, SCREEN_H, WORLD_W, WORLD_H)
        self.world = World()
        self.best = load_highscore()

        self.mode = 'menu'
        self.particles: List[Particle] = []

        mid = (GRID_W//2, GRID_H//2)
        start = [mid, (mid[0]-1, mid[1]), (mid[0]-2, mid[1]), (mid[0]-3, mid[1])]
        self.player = Snake(start, color=(245,245,255), name='You')

        self.ai_snakes: List[AISnake] = []
        for i in range(6):
            sx = random.randint(10, GRID_W-10)
            sy = random.randint(10, GRID_H-10)
            cells = [(sx,sy), (sx-1,sy), (sx-2,sy)]
            self.ai_snakes.append(AISnake(cells, color=(random.randint(80,220), random.randint(80,220), random.randint(80,220)), name=f'CPU{i+1}'))

        self.move_timer = 0.0
        self.step_delay = BASE_STEP

    def world_pixel(self, cell: Tuple[int,int]) -> Tuple[int,int]:
        cx, cy = cell
        return cx*CELL + CELL//2, cy*CELL + CELL//2

    def handle(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                self.quit()
            elif e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_w, pygame.K_UP): self.player.set_dir((0,-1))
                if e.key in (pygame.K_s, pygame.K_DOWN): self.player.set_dir((0,1))
                if e.key in (pygame.K_a, pygame.K_LEFT): self.player.set_dir((-1,0))
                if e.key in (pygame.K_d, pygame.K_RIGHT): self.player.set_dir((1,0))
                if e.key == pygame.K_SPACE:
                    if self.mode == 'menu':
                        self.mode = 'playing'
                        self.reset()
                    elif self.mode == 'gameover':
                        self.mode = 'playing'
                        self.reset()
                if e.key == pygame.K_ESCAPE:
                    if self.mode == 'playing': self.mode = 'paused'
                    elif self.mode == 'paused': self.mode = 'playing'
                if e.key == pygame.K_LSHIFT:
                    self.player.boosting = True
            elif e.type == pygame.KEYUP:
                if e.key == pygame.K_LSHIFT:
                    self.player.boosting = False

    def reset(self):
        self.world = World()
        all_occ = set()
        mid = (GRID_W//2, GRID_H//2)
        self.player = Snake([mid, (mid[0]-1,mid[1]), (mid[0]-2,mid[1])], color=(245,245,255), name='You')
        all_occ.update(self.player.cells)
        self.ai_snakes = []
        for i in range(6):
            placed=False
            attempts=0
            while not placed and attempts<200:
                attempts+=1
                sx = random.randint(10, GRID_W-10)
                sy = random.randint(10, GRID_H-10)
                cells = [(sx,sy),(sx-1,sy),(sx-2,sy)]
                if any(c in all_occ for c in cells):
                    continue
                placed=True
                s = AISnake(cells, color=(random.randint(80,220), random.randint(80,220), random.randint(80,220)), name=f'CPU{i+1}')
                self.ai_snakes.append(s)
                all_occ.update(cells)
        self.world.spawn_random(all_occ)
        self.particles = []
        self.move_timer = 0.0
        self.step_delay = BASE_STEP
        self.player.score = 0

    def quit(self):
        if self.player.score > self.best:
            save_highscore(self.player.score)
        pygame.quit()
        raise SystemExit

    def update(self, dt):
        if self.mode != 'playing':
            return
        # spawn fruits
        occupied = set()
        for s in [self.player] + self.ai_snakes:
            occupied.update(s.cells)
        self.world.spawn_random(occupied)

        # adjust speed if boosting
        self.step_delay = BOOST_MULT if self.player.boosting else BASE_STEP

        self.move_timer += dt
        steps = 0
        max_steps = 4
        while self.move_timer >= self.step_delay and steps < max_steps:
            self.move_timer -= self.step_delay
            steps += 1

            # AI decide
            fruits_for_ai = list(self.world.fruits)
            for ai in self.ai_snakes:
                ai.decide(fruits_for_ai, [self.player] + self.ai_snakes)

            # record old heads (not strictly needed but useful)
            # step all snakes
            for s in [self.player] + self.ai_snakes:
                s.step(wrap=False)

            # boosting cost for player
            if self.player.boosting:
                lost = BOOST_COST_PER_SEC * self.step_delay
                # probabilistic rounding
                whole = int(lost)
                frac = lost - whole
                lost_int = whole + (1 if random.random() < frac else 0)
                if lost_int > 0:
                    self.player.shrink_segments(lost_int)

            # FRUIT PICKUP: after stepping, check every snake head for fruit
            for s in [self.player] + self.ai_snakes:
                if not s.alive: continue
                head = s.cells[0]
                ftype = self.world.remove_at(head)
                if ftype:
                    info = FRUIT_TYPES.get(ftype, FRUIT_TYPES['normal'])
                    if info['grow'] > 0:
                        s.grow += info['grow']
                    s.score += info['score']
                    # boost fruit
                    if ftype == 'boost':
                        s.boost_meter = clamp(s.boost_meter + 3.0, 0, 8.0)
                    # particles
                    px,py = self.world_pixel(head)
                    for _ in range(10):
                        self.particles.append(Particle(px,py, info['col']))

            # COLLISIONS: build occupancy map after this step
            occ: Dict[Tuple[int,int], List[Tuple[Snake,int]]] = {}
            for s in [self.player] + self.ai_snakes:
                if not s.alive: continue
                for idx, cell in enumerate(s.cells):
                    occ.setdefault(cell, []).append((s, idx))

            # First handle head-to-head clashes: if multiple heads in same cell -> all those snakes die
            head_positions: Dict[Tuple[int,int], List[Snake]] = {}
            for s in [self.player] + self.ai_snakes:
                if not s.alive: continue
                head = s.cells[0]
                head_positions.setdefault(head, []).append(s)
            for pos, snakes_here in head_positions.items():
                if len(snakes_here) > 1:
                    # clash -> all die
                    for sn in snakes_here:
                        sn.alive = False

            # Now handle head into other's body (including head cell that survived previous step but was body of another)
            for s in [self.player] + self.ai_snakes:
                if not s.alive: continue
                head = s.cells[0]
                occupants = occ.get(head, [])
                # occupants includes (s,0) always; check others
                for (other, idx) in occupants:
                    if other is s:
                        continue
                    # if head collided into other's body (idx>0): moving head snake dies
                    if idx > 0:
                        s.alive = False
                        # optionally convert victim's body to fruits later when they die
                        break
                    # if idx==0 it was handled as head-to-head above

            # After processing collisions, remove dead AI and convert bodies to fruits
            for s in list(self.ai_snakes):
                if not s.alive:
                    for seg in s.cells[2:]:
                        if random.random() < 0.6:
                            self.world.fruits.append((seg, 'normal'))
                    self.ai_snakes.remove(s)
                    # spawn replacement safely
                    attempts = 0
                    placed = False
                    while not placed and attempts < 200:
                        attempts += 1
                        sx = random.randint(10, GRID_W-10)
                        sy = random.randint(10, GRID_H-10)
                        cells = [(sx,sy),(sx-1,sy),(sx-2,sy)]
                        # don't place on occupied
                        if any(c in occ for c in cells):
                            continue
                        placed = True
                        self.ai_snakes.append(AISnake(cells, color=(random.randint(80,220),random.randint(80,220),random.randint(80,220))))

            # player death handling: if player died, convert some of their body to fruits
            if not self.player.alive:
                for seg in self.player.cells[2:]:
                    if random.random() < 0.6:
                        self.world.fruits.append((seg, 'normal'))

        # update particles
        for p in list(self.particles):
            p.update(dt)
            if p.life <= 0:
                self.particles.remove(p)

        # camera follow
        if self.player.alive:
            px,py = self.world_pixel(self.player.cells[0])
            self.camera.follow(px,py)

        if self.player.score > self.best:
            self.best = self.player.score

        if not self.player.alive:
            self.mode = 'gameover'
            save_highscore(self.best)

    def world_pixel(self, cell: Tuple[int,int]) -> Tuple[int,int]:
        cx, cy = cell
        return cx*CELL + CELL//2, cy*CELL + CELL//2
    
   