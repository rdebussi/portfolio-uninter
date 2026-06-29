import math
import random
import pygame
from pygame.math import Vector2

from . import config as C


def ngon(center, radius, sides, rotation=0.0):
    cx, cy = center
    pts = []
    for i in range(sides):
        ang = rotation + (2 * math.pi * i / sides)
        pts.append((cx + math.cos(ang) * radius, cy + math.sin(ang) * radius))
    return pts


def lerp_color(a, b, t):
    t = max(0.0, min(1.0, t))
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))


class Bullet:
    def __init__(self, pos, vel, damage, friendly=True, radius=C.BULLET_RADIUS, color=None):
        self.pos = Vector2(pos)
        self.vel = Vector2(vel)
        self.damage = damage
        self.friendly = friendly
        self.radius = radius
        self.color = color or (C.BULLET_COLOR if friendly else C.EBULLET_COLOR)
        self.life = C.BULLET_LIFE
        self.alive = True
        self.trail = []

    def update(self, dt, bounds):
        self.pos += self.vel * dt
        self.life -= dt
        self.trail.append((self.pos.x, self.pos.y))
        if len(self.trail) > 6:
            self.trail.pop(0)
        if self.life <= 0:
            self.alive = False
        w, h = bounds
        if not (-30 < self.pos.x < w + 30 and -30 < self.pos.y < h + 30):
            self.alive = False

    def draw(self, surf):
        for i, p in enumerate(self.trail):
            r = max(1, int(self.radius * (i + 1) / (len(self.trail) + 1)))
            c = lerp_color((20, 20, 30), self.color, (i + 1) / len(self.trail))
            pygame.draw.circle(surf, c, (int(p[0]), int(p[1])), r)
        pygame.draw.circle(surf, self.color, (int(self.pos.x), int(self.pos.y)), self.radius)
        pygame.draw.circle(surf, C.WHITE, (int(self.pos.x), int(self.pos.y)), max(1, self.radius - 3))


class Player:
    def __init__(self, pos):
        self.pos = Vector2(pos)
        self.vel = Vector2()
        self.radius = C.PLAYER_RADIUS
        self.max_health = C.PLAYER_MAX_HEALTH
        self.health = C.PLAYER_MAX_HEALTH
        self.aim = Vector2(1, 0)
        self.cooldown = 0.0
        self.invuln = 0.0
        self.rapid = 0.0
        self.moving = False

    def update(self, dt, move, aim_pos, bounds):
        self.vel = move * C.PLAYER_SPEED
        self.pos += self.vel * dt
        self.moving = move.length_squared() > 0

        w, h = bounds
        self.pos.x = max(self.radius, min(w - self.radius, self.pos.x))
        self.pos.y = max(self.radius, min(h - self.radius, self.pos.y))

        d = Vector2(aim_pos) - self.pos
        if d.length_squared() > 1:
            self.aim = d.normalize()

        self.cooldown = max(0.0, self.cooldown - dt)
        self.invuln = max(0.0, self.invuln - dt)
        self.rapid = max(0.0, self.rapid - dt)

    def can_shoot(self):
        return self.cooldown <= 0.0

    def shoot(self):
        self.cooldown = C.RAPID_COOLDOWN if self.rapid > 0 else C.BASE_COOLDOWN
        d = self.aim if self.aim.length_squared() > 0 else Vector2(1, 0)
        muzzle = self.pos + d * (self.radius + 4)
        return Bullet(muzzle, d * C.BULLET_SPEED, C.BULLET_DAMAGE, friendly=True)

    def hurt(self, amount):
        if self.invuln > 0:
            return False
        self.health -= amount
        self.invuln = C.PLAYER_IFRAME
        return True

    @property
    def angle(self):
        return math.degrees(math.atan2(self.aim.y, self.aim.x))

    def draw(self, surf):
        if self.invuln > 0 and int(self.invuln * 22) % 2 == 0:
            body = C.WHITE
        else:
            body = C.PLAYER_COLOR

        ang = math.radians(self.angle)

        glow = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*C.PLAYER_GLOW, 70), (self.radius * 2, self.radius * 2), self.radius * 2)
        surf.blit(glow, (self.pos.x - self.radius * 2, self.pos.y - self.radius * 2))

        if self.moving:
            back = self.pos - self.aim * (self.radius + 2)
            flame = back - self.aim * random.randint(6, 14)
            pygame.draw.line(surf, C.RAPID_COLOR, back, flame, 5)

        def rot(px, py):
            return (self.pos.x + px * math.cos(ang) - py * math.sin(ang),
                    self.pos.y + px * math.sin(ang) + py * math.cos(ang))
        pts = [rot(18, 0), rot(-12, -12), rot(-5, 0), rot(-12, 12)]
        pygame.draw.polygon(surf, body, pts)
        pygame.draw.polygon(surf, C.WHITE, pts, 2)

        if self.rapid > 0:
            pygame.draw.circle(surf, C.RAPID_COLOR,
                               (int(self.pos.x), int(self.pos.y)), self.radius + 8, 2)


class Enemy:
    def __init__(self, pos, kind):
        cfg = C.ENEMY_TYPES[kind]
        self.kind = kind
        self.pos = Vector2(pos)
        self.vel = Vector2()
        self.max_health = cfg["hp"]
        self.health = cfg["hp"]
        self.speed = cfg["speed"]
        self.radius = cfg["radius"]
        self.damage = cfg["damage"]
        self.score = cfg["score"]
        self.color = cfg["color"]
        self.alive = True
        self.touch_cd = 0.0
        self.fire_cd = random.uniform(0.6, C.SHOOTER_FIRE_INIT)
        self.hit_flash = 0.0
        self.spin = random.uniform(0, 6.28)

    def update(self, dt, target, enemy_bullets):
        to_target = target - self.pos
        dist = to_target.length()
        direction = to_target.normalize() if dist > 0 else Vector2()

        if self.kind == "shooter":
            if dist > C.SHOOTER_RANGE:
                move = direction
            elif dist < C.SHOOTER_RANGE - 70:
                move = -direction
            else:
                move = direction.rotate(90) * 0.5
            self.vel = move * self.speed
            self.fire_cd -= dt
            if self.fire_cd <= 0 and dist < C.SHOOTER_RANGE + 90:
                self.fire_cd = C.SHOOTER_FIRE
                if dist > 0:
                    enemy_bullets.append(
                        Bullet(self.pos + direction * self.radius,
                               direction * C.EBULLET_SPEED,
                               self.damage, friendly=False, radius=C.EBULLET_RADIUS))
        else:
            self.vel = direction * self.speed

        self.pos += self.vel * dt
        self.touch_cd = max(0.0, self.touch_cd - dt)
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.spin += dt * 1.5

    def hurt(self, dmg):
        self.health -= dmg
        self.hit_flash = 0.08
        if self.health <= 0:
            self.alive = False
            return True
        return False

    def draw(self, surf):
        color = C.WHITE if self.hit_flash > 0 else self.color
        cx, cy = int(self.pos.x), int(self.pos.y)

        if self.kind == "fast":
            pts = ngon((cx, cy), self.radius, 4, self.spin)
            pygame.draw.polygon(surf, color, pts)
            pygame.draw.polygon(surf, C.WHITE, pts, 2)
        elif self.kind == "tank":
            pts = ngon((cx, cy), self.radius, 6, self.spin * 0.3)
            pygame.draw.polygon(surf, color, pts)
            pygame.draw.polygon(surf, C.WHITE, pts, 3)
            pygame.draw.circle(surf, lerp_color(color, (0, 0, 0), 0.3), (cx, cy), self.radius // 2)
        elif self.kind == "shooter":
            pts = ngon((cx, cy), self.radius, 5, self.spin)
            pygame.draw.polygon(surf, color, pts)
            pygame.draw.polygon(surf, C.WHITE, pts, 2)
            pygame.draw.circle(surf, C.EBULLET_COLOR, (cx, cy), 4)
        else:
            pygame.draw.circle(surf, color, (cx, cy), self.radius)
            pygame.draw.circle(surf, C.WHITE, (cx, cy), self.radius, 2)
            pygame.draw.circle(surf, lerp_color(color, (0, 0, 0), 0.4), (cx, cy), self.radius // 2)

        if self.health < self.max_health:
            w = self.radius * 2
            ratio = max(0.0, self.health / self.max_health)
            bx, by = cx - self.radius, cy - self.radius - 8
            pygame.draw.rect(surf, (30, 30, 40), (bx, by, w, 4))
            pygame.draw.rect(surf, C.HP_GREEN, (bx, by, int(w * ratio), 4))


class Pickup:
    def __init__(self, pos, kind):
        self.pos = Vector2(pos)
        self.kind = kind
        self.radius = 12
        self.life = 12.0
        self.bob = random.uniform(0, 6.28)
        self.alive = True

    def update(self, dt):
        self.life -= dt
        self.bob += dt * 4
        if self.life <= 0:
            self.alive = False

    def draw(self, surf):
        if self.life < 3 and int(self.life * 6) % 2 == 0:
            return
        cx, cy = int(self.pos.x), int(self.pos.y + math.sin(self.bob) * 3)
        if self.kind == "health":
            pygame.draw.circle(surf, C.HP_GREEN, (cx, cy), self.radius)
            pygame.draw.rect(surf, C.WHITE, (cx - 6, cy - 2, 12, 4))
            pygame.draw.rect(surf, C.WHITE, (cx - 2, cy - 6, 4, 12))
        else:
            pygame.draw.circle(surf, C.RAPID_COLOR, (cx, cy), self.radius)
            pygame.draw.polygon(surf, C.WHITE,
                                [(cx - 3, cy - 7), (cx + 4, cy - 1),
                                 (cx, cy - 1), (cx + 3, cy + 7),
                                 (cx - 4, cy + 1), (cx, cy + 1)])


class Particle:
    __slots__ = ("pos", "vel", "life", "max_life", "color", "radius")

    def __init__(self, pos, vel, life, color, radius):
        self.pos = Vector2(pos)
        self.vel = Vector2(vel)
        self.life = life
        self.max_life = life
        self.color = color
        self.radius = radius

    def update(self, dt):
        self.pos += self.vel * dt
        self.vel *= 0.92
        self.life -= dt


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def burst(self, pos, color, count=12, speed=180, life=0.5, radius=4):
        for _ in range(count):
            ang = random.uniform(0, 6.2832)
            spd = random.uniform(speed * 0.3, speed)
            vel = (math.cos(ang) * spd, math.sin(ang) * spd)
            self.particles.append(
                Particle(pos, vel, random.uniform(life * 0.5, life), color, radius))

    def update(self, dt):
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]

    def draw(self, surf):
        for p in self.particles:
            t = max(0.0, p.life / p.max_life)
            r = max(1, int(p.radius * t))
            c = lerp_color((10, 10, 18), p.color, t)
            pygame.draw.circle(surf, c, (int(p.pos.x), int(p.pos.y)), r)
