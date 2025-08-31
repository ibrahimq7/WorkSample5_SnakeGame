from config import *
from util import *
from particles import *
from operations import *
from maps import *
from Area import *
from Bot import *
from util import *
from snakes import *



class Main(Game):
     def loop(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle()
            self.update(dt)
            self.render()

if __name__ == '__main__':
    Main().loop()