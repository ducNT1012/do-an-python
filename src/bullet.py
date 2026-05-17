import pygame as pg

from settings import BULLET_COLOR, BULLET_SPEED, WIDTH, HEIGHT


class Bullet:
    def __init__(self, x, y, direction, owner):
        self.rect = pg.Rect(0, 0, 8, 8)
        self.rect.center = (x, y)
        self.direction = direction.normalize()
        self.owner = owner
        self.alive = True

    def update(self, dt):
        self.rect.x += int(self.direction.x * BULLET_SPEED)
        self.rect.y += int(self.direction.y * BULLET_SPEED)
        if self.rect.right < 0 or self.rect.left > WIDTH or self.rect.bottom < 0 or self.rect.top > HEIGHT:
            self.alive = False

    def draw(self, screen):
        pg.draw.rect(screen, BULLET_COLOR, self.rect)
