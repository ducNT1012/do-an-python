import pygame as pg

from settings import TILE


class Obstacle:
    def __init__(self, x, y):
        self.rect = pg.Rect(x, y, TILE, TILE)

    def draw(self, screen, color):
        pg.draw.rect(screen, color, self.rect)
