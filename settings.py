"""
settings.py
===========
Every constant the game uses, in one place, so the game can be re-balanced
without hunting through the code.
"""

import os

# --- Folders ---------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "assets", "images")
SOUND_DIR = os.path.join(BASE_DIR, "assets", "sounds")

# --- Window ----------------------------------------------------------
WIDTH, HEIGHT = 800, 600
FPS = 60
TITLE = "Star Breaker"

# --- Colours ---------------------------------------------------------
BLACK = (10, 12, 24)
WHITE = (240, 245, 255)
CYAN = (90, 220, 255)
YELLOW = (255, 220, 90)
ORANGE = (255, 150, 60)
RED = (255, 85, 85)
GREY = (130, 140, 160)

# --- Player ----------------------------------------------------------
PLAYER_SPEED = 380          # pixels per second
PLAYER_LIVES = 3
SHOOT_DELAY = 0.25          # seconds between shots
INVULN_TIME = 1.5           # seconds of safety after being hit

# --- Bullet ----------------------------------------------------------
BULLET_SPEED = 620

# --- Asteroids -------------------------------------------------------
ASTEROID_MIN_SPEED = 90
ASTEROID_MAX_SPEED = 170
SPAWN_DELAY = 1.1           # seconds between asteroids at level 1

# --- Gems ------------------------------------------------------------
GEM_SPEED = 130
GEM_DELAY = 7.0             # seconds between gem drops
GEM_POINTS = 50

# --- Scoring ---------------------------------------------------------
BIG_POINTS = 20
SMALL_POINTS = 10
LEVEL_UP_SCORE = 400        # score needed to reach the next level
