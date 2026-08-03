"""
Star Breaker -- main.py
=======================
Run the game with:   python main.py

This file holds the last two classes:

    Game -- sets up the window, runs the main loop, spawns things,
            checks collisions and keeps the score
    HUD  -- draws the score bar and the menu / game-over screens

Together with the five classes in sprites.py that makes seven classes in total.
"""

import os
import random
import sys

import pygame

from settings import (ASTEROID_MIN_SPEED, BIG_POINTS, BLACK, CYAN, FPS,
                      GEM_DELAY, GEM_POINTS, GREY, HEIGHT, IMAGE_DIR,
                      LEVEL_UP_SCORE, ORANGE, RED, SMALL_POINTS, SOUND_DIR,
                      SPAWN_DELAY, TITLE, WHITE, WIDTH, YELLOW)
from sprites import Asteroid, Bullet, Explosion, Gem, Player

# The three screens the game can be showing.
MENU, PLAYING, GAME_OVER = "menu", "playing", "game_over"


class HUD:
    """Everything the player reads: the score bar and the full-screen texts."""

    def __init__(self, game):
        self.game = game
        self.big = pygame.font.Font(None, 72)
        self.medium = pygame.font.Font(None, 40)
        self.small = pygame.font.Font(None, 28)

    def centre(self, surface, text, font, y, colour=WHITE):
        label = font.render(text, True, colour)
        surface.blit(label, label.get_rect(center=(WIDTH // 2, y)))

    def draw_bar(self, surface):
        """Score on the left, level in the middle, lives on the right."""
        game = self.game
        surface.blit(self.medium.render("SCORE %d" % game.score, True, WHITE), (16, 14))
        self.centre(surface, "LEVEL %d" % game.level, self.small, 26, CYAN)

        icon = game.images["ship_small"]
        for i in range(max(0, game.player.lives)):
            surface.blit(icon, (WIDTH - 40 - i * 34, 14))

    def draw_menu(self, surface):
        self.centre(surface, "STAR BREAKER", self.big, 180, CYAN)
        self.centre(surface, "Shoot the asteroids before they hit you.",
                    self.small, 240, GREY)
        self.centre(surface, "Big asteroids split in two -- watch out!",
                    self.small, 270, GREY)
        self.centre(surface, "MOVE  Left / Right arrows", self.small, 330)
        self.centre(surface, "SHOOT  Space", self.small, 360)
        self.centre(surface, "Press SPACE to start", self.medium, 440, YELLOW)

    def draw_game_over(self, surface):
        game = self.game
        self.centre(surface, "GAME OVER", self.big, 200, RED)
        self.centre(surface, "Final score: %d" % game.score, self.medium, 270)
        self.centre(surface, "Best score: %d" % game.best, self.small, 310, YELLOW)
        self.centre(surface, "Press SPACE to play again", self.medium, 390, WHITE)


class Game:
    """Owns the window, the sprite groups and the rules of the game."""

    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass                      # no sound card -- play silently
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        self.images = {}
        self.sounds = {}
        self.load_assets()

        self.hud = HUD(self)
        self.best = 0
        self.state = MENU
        self.new_game()

    # ------------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------------
    def load_assets(self):
        """Load every png and wav from the assets folder into two dictionaries."""
        for filename in os.listdir(IMAGE_DIR):
            if filename.endswith(".png"):
                name = filename[:-4]
                self.images[name] = pygame.image.load(
                    os.path.join(IMAGE_DIR, filename)).convert_alpha()
        # A small copy of the ship is used as the "lives" icon.
        self.images["ship_small"] = pygame.transform.smoothscale(
            self.images["ship"], (28, 22))

        if pygame.mixer.get_init():
            for filename in os.listdir(SOUND_DIR):
                if filename.endswith(".wav"):
                    self.sounds[filename[:-4]] = pygame.mixer.Sound(
                        os.path.join(SOUND_DIR, filename))

    def new_game(self):
        """Reset everything for a fresh attempt."""
        self.bullets = pygame.sprite.Group()
        self.asteroids = pygame.sprite.Group()
        self.gems = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        self.player = Player(self)

        self.score = 0
        self.level = 1
        self.spawn_timer = 1.0
        self.gem_timer = GEM_DELAY
        self.stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT),
                       random.choice([20, 40, 70])] for _ in range(60)]

    def play(self, name, volume=0.4):
        sound = self.sounds.get(name)
        if sound:
            sound.set_volume(volume)
            sound.play()

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0     # seconds since last frame
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()
        sys.exit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE and self.state in (MENU, GAME_OVER):
                    self.new_game()
                    self.state = PLAYING

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------
    def update(self, dt):
        self.scroll_stars(dt)
        self.explosions.update(dt)
        if self.state != PLAYING:
            return

        self.player.update(dt)
        self.bullets.update(dt)
        self.asteroids.update(dt)
        self.gems.update(dt)

        self.spawn(dt)
        self.check_collisions()
        self.check_level_up()

        if self.player.lives <= 0:
            self.state = GAME_OVER
            self.best = max(self.best, self.score)
            self.play("gameover", 0.5)

    def spawn(self, dt):
        """Drop a new asteroid on a timer that speeds up as the level rises."""
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_timer = max(0.35, SPAWN_DELAY - self.level * 0.06)
            self.asteroids.add(Asteroid(self))

        self.gem_timer -= dt
        if self.gem_timer <= 0:
            self.gem_timer = GEM_DELAY
            self.gems.add(Gem(self))

    def check_collisions(self):
        # Bullets hitting asteroids.
        hits = pygame.sprite.groupcollide(self.asteroids, self.bullets, False, True)
        for asteroid in hits:
            asteroid.kill()
            asteroid.split()
            self.explosions.add(Explosion(asteroid.rect.center, ORANGE,
                                          size=50 if asteroid.size == "big" else 30))
            self.score += BIG_POINTS if asteroid.size == "big" else SMALL_POINTS
            self.play("boom", 0.35)

        # Asteroids hitting the player.
        for asteroid in pygame.sprite.spritecollide(self.player, self.asteroids, False):
            if self.player.hit():
                asteroid.kill()
                self.explosions.add(Explosion(self.player.rect.center, RED, size=70))
                self.play("hurt", 0.5)
            break

        # Collecting gems.
        for gem in pygame.sprite.spritecollide(self.player, self.gems, True):
            self.score += GEM_POINTS
            self.explosions.add(Explosion(gem.rect.center, CYAN, size=45))
            self.play("gem", 0.5)

    def check_level_up(self):
        if self.score >= self.level * LEVEL_UP_SCORE:
            self.level += 1

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------
    def scroll_stars(self, dt):
        """A simple moving starfield: each star has its own speed."""
        for star in self.stars:
            star[1] += star[2] * dt
            if star[1] > HEIGHT:
                star[0] = random.randint(0, WIDTH)
                star[1] = -2

    def draw(self):
        self.screen.fill(BLACK)
        for x, y, speed in self.stars:
            shade = 90 + speed * 2
            pygame.draw.circle(self.screen, (shade, shade, min(255, shade + 40)),
                               (int(x), int(y)), 1 if speed < 50 else 2)

        self.gems.draw(self.screen)
        self.asteroids.draw(self.screen)
        self.bullets.draw(self.screen)
        for explosion in self.explosions:
            explosion.draw(self.screen)

        if self.state == PLAYING:
            self.player.draw(self.screen)
            self.hud.draw_bar(self.screen)
        elif self.state == MENU:
            self.hud.draw_menu(self.screen)
        else:
            self.hud.draw_game_over(self.screen)

        pygame.display.flip()


if __name__ == "__main__":
    Game().run()
