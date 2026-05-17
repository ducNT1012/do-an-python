import sys
import pygame as pg

from settings import WIDTH, HEIGHT, FPS, BG_COLOR
from game import Game


def main():
    pg.init()
    pg.display.set_caption("Tank 2D")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    clock = pg.time.Clock()

    game = Game(screen)

    while True:
        dt = clock.tick(FPS)
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit(0)
            if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                game.handle_click(event.pos)

        keys = pg.key.get_pressed()
        game.update(dt, keys)
        game.draw()
        pg.display.flip()


if __name__ == "__main__":
    main()
