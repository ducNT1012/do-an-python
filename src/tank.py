import math
import random
import pygame as pg

from settings import (
    PLAYER_COLOR,
    ENEMY_COLOR,
    PLAYER_SPEED,
    ENEMY_SPEED,
    SHOOT_COOLDOWN,
    ENEMY_SHOOT_COOLDOWN,
    WIDTH,
    HEIGHT,
)
from bullet import Bullet


class Tank:
    def __init__(self, x, y, is_player, hp):
        self.rect = pg.Rect(x, y, 36, 36)
        self.is_player = is_player
        self.hp = hp
        self.max_hp = hp
        self.direction = pg.Vector2(0, -1)
        self.speed = PLAYER_SPEED if is_player else ENEMY_SPEED
        self.color = PLAYER_COLOR if is_player else ENEMY_COLOR
        self.last_shot = 0
        self.want_shoot = False
        self.ai_timer = 0

    def update(self, dt, keys, obstacles, target=None):
        self.want_shoot = False
        if self.is_player:
            self.handle_input(dt, keys, obstacles)
            if keys[pg.K_SPACE]:
                self.try_shoot()
        else:
            self.ai_timer += dt
            if self.ai_timer > 900:
                self.ai_timer = 0
                self.direction = random.choice(
                    [pg.Vector2(0, -1), pg.Vector2(0, 1), pg.Vector2(-1, 0), pg.Vector2(1, 0)]
                )
            self.move(dt, obstacles)
            self.ai_shoot(target)

    def handle_input(self, dt, keys, obstacles):
        move = pg.Vector2(0, 0)
        if keys[pg.K_w] or keys[pg.K_UP]:
            move.y = -1
        elif keys[pg.K_s] or keys[pg.K_DOWN]:
            move.y = 1
        elif keys[pg.K_a] or keys[pg.K_LEFT]:
            move.x = -1
        elif keys[pg.K_d] or keys[pg.K_RIGHT]:
            move.x = 1

        if move.length_squared() > 0:
            self.direction = move.normalize()
            self.move(dt, obstacles)

    def move(self, dt, obstacles):
        if self.direction.length_squared() == 0:
            return
        delta = self.direction * self.speed
        self.rect.x += int(delta.x)
        if self.collide_any(obstacles):
            self.rect.x -= int(delta.x)
        self.rect.y += int(delta.y)
        if self.collide_any(obstacles):
            self.rect.y -= int(delta.y)

        # clamp to screen bounds
        self.rect.clamp_ip(pg.Rect(0, 0, WIDTH, HEIGHT))

    def collide_any(self, obstacles):
        return any(self.rect.colliderect(ob.rect) for ob in obstacles)

    def try_shoot(self):
        now = pg.time.get_ticks()
        if now - self.last_shot >= SHOOT_COOLDOWN:
            self.last_shot = now
            self.want_shoot = True

    def ai_shoot(self, target):
        if target is None:
            return
        now = pg.time.get_ticks()
        if now - self.last_shot < ENEMY_SHOOT_COOLDOWN:
            return
        to_target = pg.Vector2(target.rect.center) - pg.Vector2(self.rect.center)
        if to_target.length() < 280:
            self.last_shot = now
            self.want_shoot = True

    def spawn_bullet(self):
        return Bullet(self.rect.centerx, self.rect.centery, self.direction, owner="player" if self.is_player else "enemy")

    def draw(self, screen):
        # shadow
        shadow = self.rect.copy()
        shadow.y += 5
        pg.draw.rect(screen, (0, 0, 0, 60), shadow, border_radius=8)

        # hull
        hull = self.rect.inflate(-4, -6)
        pg.draw.rect(screen, self.color, hull, border_radius=8)
        pg.draw.rect(screen, (30, 30, 30), hull, 2, border_radius=8)

        # treads
        tread_w = 6
        left_tread = pg.Rect(self.rect.left + 2, self.rect.top + 4, tread_w, self.rect.height - 8)
        right_tread = pg.Rect(self.rect.right - tread_w - 2, self.rect.top + 4, tread_w, self.rect.height - 8)
        pg.draw.rect(screen, (45, 45, 55), left_tread, border_radius=3)
        pg.draw.rect(screen, (45, 45, 55), right_tread, border_radius=3)

        # turret
        turret_center = self.rect.center
        pg.draw.circle(screen, (20, 20, 25), turret_center, 11)
        pg.draw.circle(screen, (120, 140, 160), turret_center, 9)

        # barrel
        barrel_len = 22
        dir_vec = self.direction if self.direction.length_squared() > 0 else pg.Vector2(0, -1)
        end = (turret_center[0] + int(dir_vec.x * barrel_len), turret_center[1] + int(dir_vec.y * barrel_len))
        pg.draw.line(screen, (20, 20, 25), turret_center, end, 6)
        pg.draw.line(screen, (150, 170, 190), turret_center, end, 3)
