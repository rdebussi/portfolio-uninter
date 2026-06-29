import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SELFTEST = "--selftest" in sys.argv
if SELFTEST:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from src.config import WIDTH, HEIGHT, TITLE
from src.audio import Audio
from src.game import Game


def make_icon():
    icon = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.polygon(icon, (90, 205, 255), [(28, 16), (6, 6), (12, 16), (6, 26)])
    pygame.draw.polygon(icon, (240, 244, 255), [(28, 16), (6, 6), (12, 16), (6, 26)], 2)
    return icon


def main():
    pygame.init()
    pygame.display.set_caption(TITLE)
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    try:
        pygame.display.set_icon(make_icon())
    except Exception:
        pass

    audio = Audio()
    game = Game(screen, audio)

    if SELFTEST:
        ok = game.selftest()
        pygame.quit()
        sys.exit(0 if ok else 1)
    else:
        game.run()


if __name__ == "__main__":
    main()
