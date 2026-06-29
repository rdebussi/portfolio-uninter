WIDTH, HEIGHT = 1000, 720
FPS = 60
TITLE = "Arena Sobrevivente"

BG_TOP   = (14, 16, 32)
BG_BOT   = (5, 6, 14)
GRID     = (26, 30, 58)
WHITE    = (240, 244, 255)
GREY     = (150, 158, 185)
DARK     = (40, 44, 70)

PLAYER_COLOR   = (90, 205, 255)
PLAYER_GLOW    = (40, 120, 185)
BULLET_COLOR   = (255, 236, 130)
EBULLET_COLOR  = (255, 95, 150)

HP_GREEN = (90, 220, 130)
HP_RED   = (232, 72, 92)
RAPID_COLOR = (255, 170, 60)

PLAYER_RADIUS     = 16
PLAYER_SPEED      = 285
PLAYER_MAX_HEALTH = 100
PLAYER_IFRAME     = 0.45
BASE_COOLDOWN     = 0.16
RAPID_COOLDOWN    = 0.07
RAPID_DURATION    = 8.0

BULLET_SPEED      = 640
BULLET_DAMAGE     = 26
BULLET_RADIUS     = 5
BULLET_LIFE       = 1.3
EBULLET_SPEED     = 300
EBULLET_RADIUS    = 7

ENEMY_TYPES = {
    "chaser":  {"hp": 50,  "speed": 98,  "radius": 17, "damage": 12, "score": 10, "color": (255, 140, 60)},
    "fast":    {"hp": 24,  "speed": 188, "radius": 11, "damage": 8,  "score": 15, "color": (120, 255, 170)},
    "tank":    {"hp": 170, "speed": 52,  "radius": 27, "damage": 22, "score": 30, "color": (200, 90, 255)},
    "shooter": {"hp": 60,  "speed": 74,  "radius": 15, "damage": 10, "score": 25, "color": (255, 90, 160)},
}

SHOOTER_RANGE = 300
SHOOTER_FIRE  = 1.5
SHOOTER_FIRE_INIT = 1.6

WAVES_TO_WIN   = 6
MAX_CONCURRENT = 16
WAVE_INTRO     = 2.2

DROP_CHANCE   = 0.13
HEALTH_AMOUNT = 22
