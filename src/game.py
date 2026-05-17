import random
import pygame as pg

from settings import (
    WIDTH,
    HEIGHT,
    WALL_COLOR,
    PLAYER_HP,
    ENEMY_HP,
    TILE,
    UI_PANEL,
    UI_PANEL_BORDER,
    UI_TEXT,
    HP_BG,
    HP_PLAYER,
    HP_ENEMY,
)
from tank import Tank
from bullet import Bullet
from obstacle import Obstacle
from effects import Explosion

class Game:
    def __init__(self, screen: pg.Surface):
        self.screen = screen
        self.state = "start"
        self.font = pg.font.SysFont("consolas", 22)
        self.big_font = pg.font.SysFont("consolas", 42)

        self.player = None
        self.enemies = []
        self.bullets = []
        self.obstacles = []
        self.effects = []

        self.score = 0
        self.target_kills = 3

        self.bg_image = pg.image.load("assets/tanks.jpg").convert()
        self.bg_image = pg.transform.smoothscale(self.bg_image, (WIDTH, HEIGHT))
        self.bg_overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        self.bg_overlay.fill((0, 0, 0, 80))
        self.spawn_world()

        self.start_btn = pg.Rect(0, 0, 220, 52)
        self.restart_btn = pg.Rect(0, 0, 220, 52)
        self.layout_buttons()

    def layout_buttons(self):
        self.start_btn.center = (WIDTH // 2, 320)
        self.restart_btn.center = (WIDTH // 2, 320)

    def spawn_world(self):
        self.player = Tank(120, 120, is_player=True, hp=PLAYER_HP)
        self.enemies = [
            Tank(760, 120, is_player=False, hp=ENEMY_HP),
            Tank(760, 360, is_player=False, hp=ENEMY_HP),
            Tank(520, 360, is_player=False, hp=ENEMY_HP),
        ]
        self.bullets = []
        self.effects = []
        self.score = 0

        self.obstacles = []
        for i in range(2, 7):
            self.obstacles.append(Obstacle(i * TILE, 4 * TILE))
        for i in range(3, 8):
            self.obstacles.append(Obstacle(5 * TILE, i * TILE))

    def update(self, dt, keys):
        if self.state == "start":
            if keys[pg.K_SPACE]:
                self.state = "play"
            return
        if self.state == "gameover":
            if keys[pg.K_r]:
                self.spawn_world()
                self.state = "play"
            return
        if self.state == "win":
            if keys[pg.K_r]:
                self.spawn_world()
                self.state = "play"
            return

        # player
        self.player.update(dt, keys, self.obstacles)
        if self.player.want_shoot:
            self.bullets.append(self.player.spawn_bullet())

        # enemies
        for enemy in self.enemies:
            enemy.update(dt, None, self.obstacles, target=self.player)
            if enemy.want_shoot:
                self.bullets.append(enemy.spawn_bullet())

        # bullets
        for b in self.bullets:
            b.update(dt)

        self.handle_collisions()
        self.cleanup()

        if self.player.hp <= 0:
            self.state = "gameover"
        if self.score >= self.target_kills:
            self.state = "win"

    def handle_click(self, pos):
        if self.state == "start":
            if self.start_btn.collidepoint(pos):
                self.state = "play"
        elif self.state in ("gameover", "win"):
            if self.restart_btn.collidepoint(pos):
                self.spawn_world()
                self.state = "play"

    def handle_collisions(self):
        for b in self.bullets:
            # wall collision
            for ob in self.obstacles:
                if b.rect.colliderect(ob.rect):
                    b.alive = False
                    break
            if not b.alive:
                continue

            # player hit
            if b.owner != "player" and b.rect.colliderect(self.player.rect):
                self.player.hp -= 1
                b.alive = False
                self.effects.append(Explosion(self.player.rect.center))
                continue

            # enemy hit
            if b.owner == "player":
                for enemy in self.enemies:
                    if b.rect.colliderect(enemy.rect):
                        enemy.hp -= 1
                        b.alive = False
                        self.effects.append(Explosion(enemy.rect.center))
                        if enemy.hp <= 0:
                            self.score += 1
                        break

    def cleanup(self):
        self.bullets = [b for b in self.bullets if b.alive]
        self.enemies = [e for e in self.enemies if e.hp > 0]
        for fx in self.effects:
            fx.update()
        self.effects = [fx for fx in self.effects if fx.alive]

    def draw_background(self):
        self.screen.blit(self.bg_image, (0, 0))
        self.screen.blit(self.bg_overlay, (0, 0))

    def draw(self):
        self.draw_background()

        if self.state == "start":
            self.draw_start()
            return
        if self.state == "gameover":
            self.draw_gameover()
            return
        if self.state == "win":
            self.draw_win()
            return

        for ob in self.obstacles:
            ob.draw(self.screen, WALL_COLOR)

        for b in self.bullets:
            b.draw(self.screen)

        for enemy in self.enemies:
            enemy.draw(self.screen)
            self.draw_hp_bar(enemy)

        self.player.draw(self.screen)
        self.draw_hp_bar(self.player)

        for fx in self.effects:
            fx.draw(self.screen)

        self.draw_hud()

    def draw_hp_bar(self, tank):
        if tank.max_hp <= 0:
            return
        bar_w = 40
        bar_h = 6
        x = tank.rect.centerx - bar_w // 2
        y = tank.rect.top - 10
        bg_rect = pg.Rect(x, y, bar_w, bar_h)
        pg.draw.rect(self.screen, HP_BG, bg_rect)
        ratio = max(tank.hp, 0) / tank.max_hp
        fill_w = int(bar_w * ratio)
        fill_rect = pg.Rect(x, y, fill_w, bar_h)
        color = HP_PLAYER if tank.is_player else HP_ENEMY
        pg.draw.rect(self.screen, color, fill_rect)

    def draw_hud(self):
        panel = pg.Rect(8, 6, 190, 54)
        pg.draw.rect(self.screen, UI_PANEL, panel, border_radius=6)
        pg.draw.rect(self.screen, UI_PANEL_BORDER, panel, 1, border_radius=6)

        hp_text = self.font.render(f"HP: {self.player.hp}", True, UI_TEXT)
        score_text = self.font.render(f"Score: {self.score}/{self.target_kills}", True, UI_TEXT)
        self.screen.blit(hp_text, (16, 12))
        self.screen.blit(score_text, (16, 34))

    def draw_button(self, rect, text):
        mouse = pg.mouse.get_pos()
        is_hover = rect.collidepoint(mouse)
        base = (50, 120, 200) if not is_hover else (70, 150, 230)
        border = (140, 180, 240)
        pg.draw.rect(self.screen, base, rect, border_radius=8)
        pg.draw.rect(self.screen, border, rect, 2, border_radius=8)
        label = self.font.render(text, True, (240, 240, 240))
        self.screen.blit(label, (rect.centerx - label.get_width() // 2, rect.centery - label.get_height() // 2))

    def draw_start(self):
        title = self.big_font.render("TANK 2D", True, (240, 240, 240))
        hint = self.font.render("Nhan SPACE hoac bam nut", True, (200, 200, 200))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))
        self.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 260))
        self.draw_button(self.start_btn, "BAT DAU")

    def draw_gameover(self):
        title = self.big_font.render("GAME OVER", True, (240, 240, 240))
        hint = self.font.render("Nhan R hoac bam nut", True, (200, 200, 200))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))
        self.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 260))
        self.draw_button(self.restart_btn, "CHOI LAI")

    def draw_win(self):
        title = self.big_font.render("YOU WIN", True, (240, 240, 240))
        hint = self.font.render("Nhan R hoac bam nut", True, (200, 200, 200))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 200))
        self.screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 260))
        self.draw_button(self.restart_btn, "CHOI LAI")
