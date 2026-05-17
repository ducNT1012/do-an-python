import pygame as pg

from settings import EXPLOSION_COLORS


class Explosion:
    def __init__(self, pos):
        self.pos = pg.Vector2(pos)
        self.frame = 0
        self.alive = True
        self.timer = 0

    def update(self):
        self.timer += 1
        if self.timer % 3 == 0:
            self.frame += 1
        if self.frame >= len(EXPLOSION_COLORS):
            self.alive = False

    def draw(self, screen):
        if not self.alive:
            return
        color = EXPLOSION_COLORS[self.frame]
        radius = 10 + self.frame * 6
        pg.draw.circle(screen, color, self.pos, radius)
        pg.draw.circle(screen, (255, 255, 255), self.pos, max(2, radius - 6), 1)
