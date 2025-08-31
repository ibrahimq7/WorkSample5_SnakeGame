from Area import *
from Bot import *
from config import *
from maps import *
from operations import *
from particles import *
from snakes import *
from util import *

class trans:

    def render(self):
        self.draw_background()
        self.draw_grid_subtle()
        self.draw_fruits()
        for ai in self.ai_snakes:
            if ai.alive:
                self.draw_snake_visual(ai)
        if self.player.alive:
            self.draw_snake_visual(self.player)
        for p in self.particles:
            p.draw(self.screen)
        self.draw_minimap()
        self.draw_ui()
        if self.mode == 'menu':
            t = self.big.render('Snake — Battle', True, COL_UI)
            self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, 60))
            s = self.font.render('Press SPACE to start — Hold SHIFT to boost (costs length)', True, COL_UI)
            self.screen.blit(s, (SCREEN_W//2 - s.get_width()//2, 140))
        if self.mode == 'paused':
            t = self.big.render('Paused', True, COL_UI)
            self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, SCREEN_H//2 - 40))
        if self.mode == 'gameover':
            t = self.big.render('Game Over', True, COL_UI)
            self.screen.blit(t, (SCREEN_W//2 - t.get_width()//2, SCREEN_H//2 - 40))
            s = self.font.render(f'Your Score: {self.player.score}  Best: {self.best}  Press SPACE to retry', True, COL_UI)
            self.screen.blit(s, (SCREEN_W//2 - s.get_width()//2, SCREEN_H//2 + 30))
        pygame.display.flip()


    def draw_background(self):
        surf = pygame.Surface((SCREEN_W, SCREEN_H))
        for y in range(SCREEN_H):
            t = y/SCREEN_H
            r = int(clamp((1-t)*COL_BG_TOP[0] + t*COL_BG_BOT[0],0,255))
            g = int(clamp((1-t)*COL_BG_TOP[1] + t*COL_BG_BOT[1],0,255))
            b = int(clamp((1-t)*COL_BG_TOP[2] + t*COL_BG_BOT[2],0,255))
            pygame.draw.line(surf, (r,g,b), (0,y), (SCREEN_W,y))
        self.screen.blit(surf, (0,0))

    def draw_grid_subtle(self):
        s=pygame.Surface((WORLD_W, WORLD_H), pygame.SRCALPHA)
        col=(255,255,255,7)
        for x in range(0, WORLD_W, CELL*4):
            pygame.draw.line(s,col,(x,0),(x,WORLD_H))
        for y in range(0, WORLD_H, CELL*4):
            pygame.draw.line(s,col,(0,y),(WORLD_W,y))
        self.screen.blit(s, (-self.camera.x, -self.camera.y))

    def draw_fruits(self):
        for (cpos, t) in list(self.world.fruits):
            wx,wy = self.world_pixel(cpos)
            sx,sy = self.camera.world_to_screen(wx,wy)
            info = FRUIT_TYPES.get(t, FRUIT_TYPES['normal'])
            r = int(CELL*0.9/2)
            s=pygame.Surface((r*2+4, r*2+4), pygame.SRCALPHA)
            pygame.draw.circle(s, info['col'], (r+2,r+2), r)
            pygame.draw.circle(s, (255,255,255,130), (r-4+2,r-6+2), max(2, r//3))
            self.screen.blit(s, (sx-r-2, sy-r-2))

    def draw_snake_visual(self, snake: Snake):
        for i,cell in enumerate(snake.cells):
            wx,wy = self.world_pixel(cell)
            sx,sy = self.camera.world_to_screen(wx,wy)
            t = i
            size = int(CELL*(0.95 - 0.02*t))
            size = max(6,size)
            surf=pygame.Surface((size*2+4,size*2+4), pygame.SRCALPHA)
            col = snake.color
            outline = (max(0,col[0]-60), max(0,col[1]-60), max(0,col[2]-60))
            pygame.draw.circle(surf, outline, (size+2,size+2), size+1)
            pygame.draw.circle(surf, col, (size+2,size+2), size)
            self.screen.blit(surf, (sx-size-2, sy-size-2))
        # face
        head = snake.cells[0]
        wx,wy = self.world_pixel(head)
        sx,sy = self.camera.world_to_screen(wx,wy)
        face_size = int(CELL*0.6)
        f=pygame.Surface((face_size*2, face_size*2), pygame.SRCALPHA)
        pygame.draw.circle(f, (255,255,255,200), (face_size,face_size), face_size//2)
        pygame.draw.circle(f, (0,0,0), (face_size-6,face_size-6), max(2,face_size//8))
        pygame.draw.circle(f, (0,0,0), (face_size+6,face_size-8), max(2,face_size//8))
        self.screen.blit(f, (sx-face_size, sy-face_size-2))

    def draw_minimap(self):
        mw = 220; mh = 140
        mm = pygame.Surface((mw,mh))
        mm.fill((10,10,12))
        scale_x = mw / WORLD_W
        scale_y = mh / WORLD_H
        for (cpos,t) in self.world.fruits:
            x,y = cpos
            px = int(x*CELL*scale_x)
            py = int(y*CELL*scale_y)
            pygame.draw.circle(mm, FRUIT_TYPES.get(t)['col'], (px,py), 2)
        for s in [self.player]+self.ai_snakes:
            if not s.alive: continue
            col = s.color
            for c in s.cells[:10]:
                x,y = c
                px = int(x*CELL*scale_x)
                py = int(y*CELL*scale_y)
                pygame.draw.rect(mm, col, (px,py,2,2))
        self.screen.blit(mm, (12, 70))
        pygame.draw.rect(self.screen, (255,255,255,30), (12,70,mw,mh), 1)

    def draw_ui(self):
        txt = self.font.render(f'Score: {self.player.score}', True, COL_UI)
        self.screen.blit(txt, (14, 14))
        txt2 = self.font.render(f'Best: {self.best}', True, COL_UI)
        self.screen.blit(txt2, (14, 36))
        sp = self.font.render(f'Length: {self.player.length()}  Boost: {"ON" if self.player.boosting else "OFF"}  Fruits:{len(self.world.fruits)}', True, COL_UI)
        self.screen.blit(sp, (14, 58))

