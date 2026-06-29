import math
import random
import pygame

from . import config as C
from .entities import lerp_color

_FONTS = {}


def get_font(size, bold=False):
    key = (size, bold)
    if key not in _FONTS:
        f = pygame.font.Font(None, size)
        f.set_bold(bold)
        _FONTS[key] = f
    return _FONTS[key]


def draw_text(surf, text, size, pos, color=C.WHITE, center=False, bold=False, glow=None):
    font = get_font(size, bold)
    if glow:
        g = font.render(text, True, glow)
        gr = g.get_rect()
        if center:
            gr.center = pos
        else:
            gr.topleft = pos
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            surf.blit(g, gr.move(dx, dy))
    img = font.render(text, True, color)
    rect = img.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    surf.blit(img, rect)
    return rect


class Background:
    def __init__(self):
        self.stars = []
        for _ in range(110):
            self.stars.append([
                random.uniform(0, C.WIDTH),
                random.uniform(0, C.HEIGHT),
                random.uniform(8, 40),
                random.randint(1, 3),
            ])
        self.grad = pygame.Surface((C.WIDTH, C.HEIGHT))
        for y in range(C.HEIGHT):
            t = y / C.HEIGHT
            c = (int(C.BG_TOP[0] + (C.BG_BOT[0] - C.BG_TOP[0]) * t),
                 int(C.BG_TOP[1] + (C.BG_BOT[1] - C.BG_TOP[1]) * t),
                 int(C.BG_TOP[2] + (C.BG_BOT[2] - C.BG_TOP[2]) * t))
            pygame.draw.line(self.grad, c, (0, y), (C.WIDTH, y))

    def update(self, dt):
        for s in self.stars:
            s[1] += s[2] * dt
            if s[1] > C.HEIGHT:
                s[1] = 0
                s[0] = random.uniform(0, C.WIDTH)

    def draw(self, surf):
        surf.blit(self.grad, (0, 0))
        for x in range(0, C.WIDTH, 50):
            pygame.draw.line(surf, C.GRID, (x, 0), (x, C.HEIGHT))
        for y in range(0, C.HEIGHT, 50):
            pygame.draw.line(surf, C.GRID, (0, y), (C.WIDTH, y))
        for s in self.stars:
            shade = 120 + s[3] * 40
            pygame.draw.circle(surf, (shade, shade, min(255, shade + 30)),
                               (int(s[0]), int(s[1])), s[3])


class Button:
    def __init__(self, center, w, h, label, size=40):
        self.rect = pygame.Rect(0, 0, w, h)
        self.rect.center = center
        self.label = label
        self.size = size
        self.hover = False

    def update(self, mouse_pos):
        self.hover = self.rect.collidepoint(mouse_pos)

    def clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.rect.collidepoint(event.pos))

    def draw(self, surf):
        base = (40, 60, 95) if self.hover else (26, 34, 56)
        border = C.PLAYER_COLOR if self.hover else C.GREY
        pygame.draw.rect(surf, base, self.rect, border_radius=10)
        pygame.draw.rect(surf, border, self.rect, 2, border_radius=10)
        draw_text(surf, self.label, self.size, self.rect.center,
                  color=C.WHITE if self.hover else C.GREY, center=True, bold=True)


def draw_hud(surf, game):
    p = game.player
    bx, by, bw, bh = 24, 24, 280, 24
    pygame.draw.rect(surf, (30, 32, 48), (bx, by, bw, bh), border_radius=6)
    ratio = max(0.0, p.health / p.max_health)
    col = lerp_color(C.HP_RED, C.HP_GREEN, ratio)
    pygame.draw.rect(surf, col, (bx, by, int(bw * ratio), bh), border_radius=6)
    pygame.draw.rect(surf, C.WHITE, (bx, by, bw, bh), 2, border_radius=6)
    draw_text(surf, "VIDA  %d/%d" % (max(0, int(p.health)), p.max_health), 24,
              (bx + 10, by + 3), color=C.WHITE, bold=True)

    draw_text(surf, "ONDA %d / %d" % (game.wave, C.WAVES_TO_WIN), 36,
              (C.WIDTH // 2, 34), color=C.WHITE, center=True, bold=True, glow=(0, 0, 0))

    _right_align(surf, "PONTOS: %d" % game.score, 34, C.WIDTH - 24, 22, C.BULLET_COLOR)
    _right_align(surf, "Inimigos: %d" % len(game.enemies), 26,
                 C.WIDTH - 24, 56, C.GREY)

    if p.rapid > 0:
        draw_text(surf, "TIRO RAPIDO %.1fs" % p.rapid, 26, (24, 60),
                  color=C.RAPID_COLOR, bold=True)


def _right_align(surf, text, size, right_x, y, color):
    font = get_font(size, True)
    img = font.render(text, True, color)
    surf.blit(img, (right_x - img.get_width(), y))


def draw_wave_banner(surf, game):
    if game.intro_timer <= 0:
        return
    txt = "ONDA %d" % game.wave
    if game.wave >= C.WAVES_TO_WIN:
        txt = "ONDA FINAL!"
    draw_text(surf, txt, 90, (C.WIDTH // 2, C.HEIGHT // 2 - 20),
              color=C.PLAYER_COLOR, center=True, bold=True, glow=(0, 0, 0))
    draw_text(surf, "Prepare-se!", 40, (C.WIDTH // 2, C.HEIGHT // 2 + 50),
              color=C.WHITE, center=True)


def draw_crosshair(surf, mouse_pos):
    x, y = mouse_pos
    pygame.draw.circle(surf, C.WHITE, (x, y), 12, 2)
    pygame.draw.line(surf, C.WHITE, (x - 18, y), (x - 6, y), 2)
    pygame.draw.line(surf, C.WHITE, (x + 6, y), (x + 18, y), 2)
    pygame.draw.line(surf, C.WHITE, (x, y - 18), (x, y - 6), 2)
    pygame.draw.line(surf, C.WHITE, (x, y + 6), (x, y + 18), 2)
