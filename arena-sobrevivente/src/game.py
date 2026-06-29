import random
import pygame
from pygame.math import Vector2

from . import config as C
from . import ui
from .entities import Player, Enemy, Bullet, Pickup, ParticleSystem

MENU, PLAYING, PAUSED, GAMEOVER, VICTORY = range(5)


def build_wave(wave):
    count = 5 + wave * 3
    kinds = []
    for _ in range(count):
        roll = random.random()
        if wave <= 1:
            kind = "fast" if roll < 0.30 else "chaser"
        elif wave == 2:
            kind = ("fast" if roll < 0.30 else
                    "shooter" if roll < 0.45 else "chaser")
        elif wave <= 4:
            kind = ("fast" if roll < 0.25 else
                    "shooter" if roll < 0.45 else
                    "tank" if roll < 0.60 else "chaser")
        else:
            kind = ("fast" if roll < 0.20 else
                    "shooter" if roll < 0.45 else
                    "tank" if roll < 0.68 else "chaser")
        kinds.append(kind)
    random.shuffle(kinds)
    return kinds


def spawn_interval(wave):
    return max(0.32, 0.95 - wave * 0.07)


class Game:
    def __init__(self, screen, audio):
        self.screen = screen
        self.audio = audio
        self.clock = pygame.time.Clock()
        self.bg = ui.Background()
        self.world = pygame.Surface((C.WIDTH, C.HEIGHT))
        self.running = True
        self.state = MENU
        self.best = 0

        cx = C.WIDTH // 2
        self.btn_play = ui.Button((cx, 470), 240, 64, "JOGAR")
        self.btn_quit = ui.Button((cx, 550), 240, 64, "SAIR", size=34)
        self.btn_resume = ui.Button((cx, 360), 260, 60, "CONTINUAR", size=34)
        self.btn_menu = ui.Button((cx, 440), 260, 60, "MENU", size=34)
        self.btn_retry = ui.Button((cx, 470), 260, 64, "JOGAR DE NOVO", size=32)
        self.btn_tomenu = ui.Button((cx, 550), 260, 60, "MENU", size=34)

        self.reset_game()

    def reset_game(self):
        self.player = Player((C.WIDTH // 2, C.HEIGHT // 2))
        self.bullets = []
        self.enemy_bullets = []
        self.enemies = []
        self.pickups = []
        self.fx = ParticleSystem()
        self.score = 0
        self.kills = 0
        self.shake = 0.0
        self.wave = 0
        self.intro_timer = 0.0
        self.spawn_queue = []
        self.spawn_timer = 0.0
        self.begin_wave(1)

    def begin_wave(self, n):
        self.wave = n
        self.spawn_queue = build_wave(n)
        self.intro_timer = C.WAVE_INTRO
        self.spawn_timer = 0.0
        self.audio.play("wave")
        if n >= 2:
            self.pickups.append(Pickup(self._safe_spawn_point(), "health"))

    def _safe_spawn_point(self):
        return (random.randint(120, C.WIDTH - 120),
                random.randint(120, C.HEIGHT - 120))

    def start_game(self):
        self.reset_game()
        self.state = PLAYING

    def spawn_enemy(self, kind):
        edge = random.choice(("top", "bottom", "left", "right"))
        if edge == "top":
            pos = (random.uniform(0, C.WIDTH), -30)
        elif edge == "bottom":
            pos = (random.uniform(0, C.WIDTH), C.HEIGHT + 30)
        elif edge == "left":
            pos = (-30, random.uniform(0, C.HEIGHT))
        else:
            pos = (C.WIDTH + 30, random.uniform(0, C.HEIGHT))
        self.enemies.append(Enemy(pos, kind))

    def run(self):
        while self.running:
            dt = self.clock.tick(C.FPS) / 1000.0
            dt = min(dt, 0.05)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.handle_event(event)

            self.bg.update(dt)
            if self.state == PLAYING:
                self.update_play(dt, self.read_input())
            else:
                self.fx.update(dt)

            self.draw()
            pygame.display.flip()
        pygame.quit()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.state == MENU:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.start_game()
                elif event.key == pygame.K_ESCAPE:
                    self.running = False
            elif self.state == PLAYING:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.state = PAUSED
            elif self.state == PAUSED:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.state = PLAYING
            elif self.state in (GAMEOVER, VICTORY):
                if event.key == pygame.K_r:
                    self.start_game()
                elif event.key in (pygame.K_m, pygame.K_ESCAPE):
                    self.state = MENU

        if event.type == pygame.MOUSEBUTTONDOWN:
            mp = event.pos
            if self.state == MENU:
                if self.btn_play.rect.collidepoint(mp):
                    self.start_game()
                elif self.btn_quit.rect.collidepoint(mp):
                    self.running = False
            elif self.state == PAUSED:
                if self.btn_resume.rect.collidepoint(mp):
                    self.state = PLAYING
                elif self.btn_menu.rect.collidepoint(mp):
                    self.state = MENU
            elif self.state in (GAMEOVER, VICTORY):
                if self.btn_retry.rect.collidepoint(mp):
                    self.start_game()
                elif self.btn_tomenu.rect.collidepoint(mp):
                    self.state = MENU

    def read_input(self):
        keys = pygame.key.get_pressed()
        move = Vector2()
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move.x += 1
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            move.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            move.y += 1
        if move.length_squared() > 0:
            move = move.normalize()
        mouse = Vector2(pygame.mouse.get_pos())
        shoot = pygame.mouse.get_pressed()[0] or keys[pygame.K_SPACE]
        return {"move": move, "aim": mouse, "shoot": shoot}

    def update_play(self, dt, inp):
        bounds = (C.WIDTH, C.HEIGHT)

        if self.intro_timer > 0:
            self.intro_timer -= dt
        else:
            if self.spawn_queue:
                self.spawn_timer -= dt
                if self.spawn_timer <= 0 and len(self.enemies) < C.MAX_CONCURRENT:
                    self.spawn_enemy(self.spawn_queue.pop())
                    self.spawn_timer = spawn_interval(self.wave)

        self.player.update(dt, inp["move"], inp["aim"], bounds)
        if inp["shoot"] and self.player.can_shoot():
            self.bullets.append(self.player.shoot())
            self.audio.play("shoot")

        for b in self.bullets:
            b.update(dt, bounds)
        for b in self.enemy_bullets:
            b.update(dt, bounds)

        for e in self.enemies:
            e.update(dt, self.player.pos, self.enemy_bullets)

        for pk in self.pickups:
            pk.update(dt)

        self.fx.update(dt)
        self.shake = max(0.0, self.shake - dt * 60)

        self._collisions()

        self.bullets = [b for b in self.bullets if b.alive]
        self.enemy_bullets = [b for b in self.enemy_bullets if b.alive]
        self.enemies = [e for e in self.enemies if e.alive]
        self.pickups = [p for p in self.pickups if p.alive]

        wave_cleared = (self.intro_timer <= 0 and not self.spawn_queue and not self.enemies)
        if wave_cleared and self.wave >= C.WAVES_TO_WIN:
            self._victory()
        elif self.player.health <= 0:
            self._gameover()
        elif wave_cleared:
            self.begin_wave(self.wave + 1)

    def _collisions(self):
        p = self.player

        for b in self.bullets:
            if not b.alive:
                continue
            for e in self.enemies:
                if not e.alive:
                    continue
                if b.pos.distance_to(e.pos) <= b.radius + e.radius:
                    b.alive = False
                    self.fx.burst((b.pos.x, b.pos.y), e.color, count=6, speed=120, life=0.3, radius=3)
                    if e.hurt(b.damage):
                        self._on_enemy_death(e)
                    else:
                        self.audio.play("enemy_hit")
                    break

        for e in self.enemies:
            if e.pos.distance_to(p.pos) <= e.radius + p.radius and e.touch_cd <= 0:
                if p.hurt(e.damage):
                    e.touch_cd = 0.6
                    self.shake = 9
                    self.audio.play("player_hurt")
                    push = (e.pos - p.pos)
                    if push.length_squared() > 0:
                        e.pos += push.normalize() * 24

        for b in self.enemy_bullets:
            if b.alive and b.pos.distance_to(p.pos) <= b.radius + p.radius:
                b.alive = False
                if p.hurt(b.damage):
                    self.shake = 7
                    self.audio.play("player_hurt")

        for pk in self.pickups:
            if pk.alive and pk.pos.distance_to(p.pos) <= pk.radius + p.radius:
                pk.alive = False
                self.audio.play("pickup")
                if pk.kind == "health":
                    p.health = min(p.max_health, p.health + C.HEALTH_AMOUNT)
                else:
                    p.rapid = C.RAPID_DURATION

    def _on_enemy_death(self, e):
        self.score += e.score
        self.kills += 1
        self.fx.burst((e.pos.x, e.pos.y), e.color, count=16, speed=220, life=0.6, radius=5)
        self.audio.play("enemy_die")
        if random.random() < C.DROP_CHANCE:
            kind = "rapid" if random.random() < 0.4 else "health"
            self.pickups.append(Pickup((e.pos.x, e.pos.y), kind))

    def _victory(self):
        self.state = VICTORY
        self.best = max(self.best, self.score)
        self.audio.play("win")

    def _gameover(self):
        self.state = GAMEOVER
        self.best = max(self.best, self.score)
        self.audio.play("lose")

    def draw(self):
        self.bg.draw(self.world)

        if self.state in (PLAYING, PAUSED, GAMEOVER, VICTORY):
            for pk in self.pickups:
                pk.draw(self.world)
            for b in self.enemy_bullets:
                b.draw(self.world)
            for b in self.bullets:
                b.draw(self.world)
            for e in self.enemies:
                e.draw(self.world)
            self.fx.draw(self.world)
            if self.player.health > 0:
                self.player.draw(self.world)

        ox = oy = 0
        if self.shake > 0:
            ox = random.randint(-int(self.shake), int(self.shake))
            oy = random.randint(-int(self.shake), int(self.shake))
            self.screen.fill((0, 0, 0))
        self.screen.blit(self.world, (ox, oy))

        if self.state == MENU:
            self._draw_menu()
        elif self.state == PLAYING:
            ui.draw_hud(self.screen, self)
            ui.draw_wave_banner(self.screen, self)
            ui.draw_crosshair(self.screen, pygame.mouse.get_pos())
        elif self.state == PAUSED:
            ui.draw_hud(self.screen, self)
            self._draw_pause()
        elif self.state == GAMEOVER:
            self._draw_end(False)
        elif self.state == VICTORY:
            self._draw_end(True)

    def _dim(self, alpha=170):
        overlay = pygame.Surface((C.WIDTH, C.HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 6, 14, alpha))
        self.screen.blit(overlay, (0, 0))

    def _draw_menu(self):
        mp = pygame.mouse.get_pos()
        ui.draw_text(self.screen, "ARENA", 130, (C.WIDTH // 2, 150),
                     color=C.PLAYER_COLOR, center=True, bold=True, glow=(0, 0, 0))
        ui.draw_text(self.screen, "SOBREVIVENTE", 70, (C.WIDTH // 2, 240),
                     color=C.WHITE, center=True, bold=True, glow=(0, 0, 0))

        box = pygame.Rect(0, 0, 560, 150)
        box.center = (C.WIDTH // 2, 350)
        s = pygame.Surface(box.size, pygame.SRCALPHA)
        s.fill((20, 24, 42, 200))
        self.screen.blit(s, box.topleft)
        pygame.draw.rect(self.screen, C.GREY, box, 2, border_radius=10)
        ui.draw_text(self.screen, "CONTROLES", 30, (box.centerx, box.top + 22),
                     color=C.BULLET_COLOR, center=True, bold=True)
        controls = [
            "WASD / Setas  -  Mover",
            "Mouse  -  Mirar",
            "Botao esquerdo / ESPACO  -  Atirar",
            "P / ESC  -  Pausar      ENTER  -  Jogar",
        ]
        for i, line in enumerate(controls):
            ui.draw_text(self.screen, line, 28, (box.centerx, box.top + 58 + i * 24),
                         color=C.WHITE, center=True)

        self.btn_play.update(mp)
        self.btn_quit.update(mp)
        self.btn_play.draw(self.screen)
        self.btn_quit.draw(self.screen)
        ui.draw_text(self.screen, "Objetivo: sobreviva a %d ondas de inimigos!" % C.WAVES_TO_WIN,
                     26, (C.WIDTH // 2, C.HEIGHT - 28), color=C.GREY, center=True)

    def _draw_pause(self):
        self._dim(150)
        ui.draw_text(self.screen, "PAUSADO", 90, (C.WIDTH // 2, 230),
                     color=C.WHITE, center=True, bold=True)
        mp = pygame.mouse.get_pos()
        self.btn_resume.update(mp)
        self.btn_menu.update(mp)
        self.btn_resume.draw(self.screen)
        self.btn_menu.draw(self.screen)

    def _draw_end(self, won):
        self._dim(180)
        if won:
            ui.draw_text(self.screen, "VITORIA!", 120, (C.WIDTH // 2, 180),
                         color=C.HP_GREEN, center=True, bold=True, glow=(0, 0, 0))
            ui.draw_text(self.screen, "Voce sobreviveu a todas as ondas!", 38,
                         (C.WIDTH // 2, 270), color=C.WHITE, center=True)
        else:
            ui.draw_text(self.screen, "FIM DE JOGO", 110, (C.WIDTH // 2, 180),
                         color=C.HP_RED, center=True, bold=True, glow=(0, 0, 0))
            ui.draw_text(self.screen, "Voce chegou ate a onda %d." % self.wave, 38,
                         (C.WIDTH // 2, 270), color=C.WHITE, center=True)

        ui.draw_text(self.screen, "Pontuacao: %d" % self.score, 50,
                     (C.WIDTH // 2, 340), color=C.BULLET_COLOR, center=True, bold=True)
        ui.draw_text(self.screen, "Recorde: %d   |   Abates: %d" % (self.best, self.kills),
                     30, (C.WIDTH // 2, 390), color=C.GREY, center=True)

        mp = pygame.mouse.get_pos()
        self.btn_retry.update(mp)
        self.btn_tomenu.update(mp)
        self.btn_retry.draw(self.screen)
        self.btn_tomenu.draw(self.screen)
        ui.draw_text(self.screen, "R - jogar de novo     M - menu", 26,
                     (C.WIDTH // 2, C.HEIGHT - 30), color=C.GREY, center=True)

    def selftest(self, frames=12000):
        print("[selftest] iniciando...")
        self.state = MENU
        self.draw()

        self.start_game()
        dt = 1.0 / C.FPS
        i = 0
        for i in range(frames):
            if self.enemies:
                alvo = min(self.enemies, key=lambda e: e.pos.distance_to(self.player.pos))
                aim = alvo.pos
                d = alvo.pos - self.player.pos
                dist = d.length()
                if dist > 0 and dist < 150:
                    mv = -d.normalize()
                elif dist > 0:
                    mv = d.normalize().rotate(70)
                else:
                    mv = Vector2()
            else:
                aim = self.player.pos + Vector2(1, 0)
                mv = Vector2()
            self.update_play(dt, {"move": mv, "aim": aim, "shoot": True})
            self.draw()
            if self.state in (GAMEOVER, VICTORY):
                break
        assert 0 <= self.player.health <= self.player.max_health
        print("[selftest] apos %d quadros: estado=%s onda=%d pontos=%d vida=%d"
              % (i + 1, self.state, self.wave, self.score, int(self.player.health)))

        self.start_game()
        self.player.invuln = 0
        self.player.health = 1
        self.enemies = [Enemy((self.player.pos.x + 5, self.player.pos.y), "tank")]
        self.update_play(dt, {"move": Vector2(), "aim": self.player.pos, "shoot": False})
        assert self.state == GAMEOVER, "derrota nao acionou"
        self._draw_end(False)
        print("[selftest] derrota OK")

        self.start_game()
        self.wave = C.WAVES_TO_WIN
        self.spawn_queue = []
        self.enemies = []
        self.intro_timer = 0
        self.update_play(dt, {"move": Vector2(), "aim": self.player.pos, "shoot": False})
        assert self.state == VICTORY, "vitoria nao acionou"
        self._draw_end(True)
        print("[selftest] vitoria OK")

        print("[selftest] TUDO OK")
        return True
