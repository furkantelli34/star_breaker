"""
sprites.py
==========
The five moving objects in the game.  All of them inherit from
pygame.sprite.Sprite, so they can live in sprite groups and be updated and
drawn with a single call from the Game class.

    Player     -- the ship the human controls
    Bullet     -- what the player shoots
    Asteroid   -- the falling hazard (big ones split into small ones)
    Gem        -- a bonus collectable
    Explosion  -- the puff of light left behind when something is destroyed
"""

import random

import pygame

from settings import (ASTEROID_MAX_SPEED, ASTEROID_MIN_SPEED, BULLET_SPEED,
                      GEM_SPEED, HEIGHT, INVULN_TIME, PLAYER_LIVES,
                      PLAYER_SPEED, SHOOT_DELAY, WIDTH)


class Player(pygame.sprite.Sprite):
    """The ship. Moves left and right along the bottom of the screen and shoots."""

    def __init__(self, game):
        super().__init__()
        self.game = game
        self.image = game.images["ship"]
        self.rect = self.image.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))
        self.lives = PLAYER_LIVES
        self.shoot_timer = 0.0
        self.invuln = 0.0            # counts down; while > 0 the ship is safe

    def update(self, dt):
        keys = pygame.key.get_pressed()

        # --- movement ---
        direction = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction += 1
        self.rect.x += direction * PLAYER_SPEED * dt
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))   # stay on screen

        # --- shooting (hold the key to keep firing) ---
        self.shoot_timer -= dt
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP]) and self.shoot_timer <= 0:
            self.shoot()

        self.invuln = max(0.0, self.invuln - dt)

    def shoot(self):
        self.shoot_timer = SHOOT_DELAY
        self.game.bullets.add(Bullet(self.game, self.rect.midtop))
        self.game.play("shoot")

    def hit(self):
        """Called when an asteroid touches the ship. Returns True if it counted."""
        if self.invuln > 0:
            return False
        self.lives -= 1
        self.invuln = INVULN_TIME
        return True

    def draw(self, surface):
        # Blink while invulnerable so the player can see the safe period.
        if self.invuln > 0 and int(self.invuln * 10) % 2 == 0:
            return
        surface.blit(self.image, self.rect)


class Bullet(pygame.sprite.Sprite):
    """A single shot travelling straight up. Removes itself off-screen."""

    def __init__(self, game, pos):
        super().__init__()
        self.image = game.images["bullet"]
        self.rect = self.image.get_rect(midbottom=pos)
        self.y = float(self.rect.y)

    def update(self, dt):
        self.y -= BULLET_SPEED * dt
        self.rect.y = self.y
        if self.rect.bottom < 0:
            self.kill()


class Asteroid(pygame.sprite.Sprite):
    """
    Falls from the top of the screen.

    Size "big" splits into two "small" asteroids when shot; a "small" one is
    destroyed outright. That single rule is what makes the screen get busier
    the more you shoot.
    """

    def __init__(self, game, pos=None, size="big", speed=None):
        super().__init__()
        self.game = game
        self.size = size
        self.image = game.images["asteroid_big" if size == "big" else "asteroid_small"]
        if pos is None:
            pos = (random.randint(30, WIDTH - 30), -40)
        self.rect = self.image.get_rect(center=pos)

        base = random.uniform(ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED)
        self.speed = speed if speed is not None else base + game.level * 12
        self.drift = random.uniform(-40, 40)      # slight sideways movement
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

    def update(self, dt):
        self.y += self.speed * dt
        self.x += self.drift * dt
        self.rect.topleft = (self.x, self.y)
        if self.rect.top > HEIGHT or not -60 < self.rect.centerx < WIDTH + 60:
            self.kill()

    def split(self):
        """Big asteroids leave two smaller, faster children behind."""
        if self.size != "big":
            return
        for direction in (-1, 1):
            child = Asteroid(self.game, self.rect.center, size="small",
                             speed=self.speed * 1.3)
            child.drift = direction * random.uniform(60, 110)
            self.game.asteroids.add(child)


class Gem(pygame.sprite.Sprite):
    """Bonus pickup that drifts down the screen and is worth points."""

    def __init__(self, game):
        super().__init__()
        self.image = game.images["gem"]
        self.rect = self.image.get_rect(center=(random.randint(40, WIDTH - 40), -30))
        self.y = float(self.rect.y)

    def update(self, dt):
        self.y += GEM_SPEED * dt
        self.rect.y = self.y
        if self.rect.top > HEIGHT:
            self.kill()


class Explosion(pygame.sprite.Sprite):
    """A ring of light that expands and fades, then deletes itself."""

    def __init__(self, pos, colour, size=40, life=0.35):
        super().__init__()
        self.pos = pos
        self.colour = colour
        self.size = size
        self.life = self.max_life = life
        self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=pos)

    def update(self, dt):
        self.life -= dt
        if self.life <= 0:
            self.kill()

    def draw(self, surface):
        progress = 1 - self.life / self.max_life          # 0 -> 1 over its life
        radius = int(self.size * progress) + 4
        alpha = int(220 * (1 - progress))
        blob = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(blob, (*self.colour, alpha), (radius, radius), radius, 3)
        pygame.draw.circle(blob, (*self.colour, alpha // 3), (radius, radius), radius)
        surface.blit(blob, (self.pos[0] - radius, self.pos[1] - radius))
