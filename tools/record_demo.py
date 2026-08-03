"""
tools/record_demo.py
====================
Records a video of the game playing itself.

Why this exists: Google Colab has no screen and no keyboard, so an interactive
Pygame window cannot run there. This script instead runs the real Game class
with a fake "player" (a simple bot), captures every frame, and saves the result
as demo.mp4 -- which will play fine in Colab, or as a backup video during a
presentation if a laptop fails.

Usage:
    python tools/record_demo.py            # 40 seconds of footage
    python tools/record_demo.py 20         # 20 seconds
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Must be set before pygame starts: run without a real window or sound card.
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import pygame  # noqa: E402

from settings import HEIGHT, WIDTH  # noqa: E402

OUTPUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "demo.mp4")
GAME_FPS = 60
VIDEO_FPS = 30          # record every second frame


class BotKeys:
    """
    Pretends to be pygame.key.get_pressed().

    The bot lines its ship up under the nearest asteroid and fires, but dodges
    sideways if something is about to land on top of it.
    """

    def __init__(self, game):
        self.game = game
        self.held = set()

    def decide(self):
        game = self.game
        self.held = {pygame.K_SPACE}            # always shooting
        ship_x = game.player.rect.centerx

        asteroids = game.asteroids.sprites()
        if not asteroids:
            return

        # The closest asteroid is the one furthest down the screen.
        nearest = max(asteroids, key=lambda a: a.rect.centery)
        dx = nearest.rect.centerx - ship_x

        danger = nearest.rect.centery > HEIGHT - 220 and abs(dx) < 55
        if danger:
            self.held.add(pygame.K_LEFT if dx > 0 else pygame.K_RIGHT)   # dodge
        elif abs(dx) > 12:
            self.held.add(pygame.K_RIGHT if dx > 0 else pygame.K_LEFT)   # aim

    def __getitem__(self, key):
        return key in self.held


def record(seconds=40):
    from main import Game, GAME_OVER, PLAYING

    game = Game()
    bot = BotKeys(game)
    pygame.key.get_pressed = lambda: bot          # the bot replaces the keyboard

    game.new_game()
    game.state = PLAYING

    writer = cv2.VideoWriter(OUTPUT, cv2.VideoWriter_fourcc(*"mp4v"),
                             VIDEO_FPS, (WIDTH, HEIGHT))
    dt = 1.0 / GAME_FPS
    total_frames = int(seconds * GAME_FPS)

    for frame in range(total_frames):
        bot.decide()
        game.update(dt)
        game.draw()

        if frame % 2 == 0:                        # 60 fps game -> 30 fps video
            # Pygame stores pixels as RGB; OpenCV expects BGR.
            rgb = pygame.surfarray.array3d(game.screen).swapaxes(0, 1)
            writer.write(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))

        if game.state == GAME_OVER:
            for _ in range(VIDEO_FPS * 2):        # hold the game-over screen
                game.draw()
                rgb = pygame.surfarray.array3d(game.screen).swapaxes(0, 1)
                writer.write(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
            game.new_game()
            game.state = PLAYING

    writer.release()
    pygame.quit()
    print("Saved %s  (%d seconds, score reached %d)" % (OUTPUT, seconds, game.score))


if __name__ == "__main__":
    length = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    record(length)
