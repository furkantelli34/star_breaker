"""
tools/make_assets.py
====================
Builds the game's pictures and sounds from code, so the project needs no
downloads and uses no copyrighted material.

The finished files are already included in assets/, so you normally never need
to run this. To rebuild them:

    python tools/make_assets.py
"""

import math
import os
import random
import struct
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from settings import IMAGE_DIR, SOUND_DIR  # noqa: E402

RATE = 22050


# ---------------------------------------------------------------- images
def new_surface(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def save(surf, name):
    pygame.image.save(surf, os.path.join(IMAGE_DIR, name + ".png"))


def make_ship():
    s = new_surface(46, 40)
    pygame.draw.polygon(s, (60, 90, 150), [(23, 2), (44, 36), (23, 28), (2, 36)])
    pygame.draw.polygon(s, (120, 210, 255), [(23, 2), (44, 36), (23, 28), (2, 36)], 2)
    pygame.draw.polygon(s, (200, 240, 255), [(23, 8), (32, 28), (14, 28)])
    pygame.draw.circle(s, (255, 255, 255), (23, 22), 4)
    pygame.draw.rect(s, (255, 170, 70), (19, 28, 8, 6), border_radius=2)
    return s


def make_bullet():
    s = new_surface(8, 20)
    pygame.draw.rect(s, (255, 240, 160), (1, 0, 6, 20), border_radius=3)
    pygame.draw.rect(s, (255, 255, 255), (3, 2, 2, 12))
    return s


def make_asteroid(size, colour, seed):
    """A lumpy rock: a circle with a randomly wobbled outline."""
    rng = random.Random(seed)
    s = new_surface(size, size)
    centre, radius = size / 2, size / 2 - 3
    points = []
    for i in range(11):
        angle = i / 11 * math.tau
        r = radius * rng.uniform(0.72, 1.0)
        points.append((centre + math.cos(angle) * r, centre + math.sin(angle) * r))
    pygame.draw.polygon(s, colour, points)
    pygame.draw.polygon(s, (min(255, colour[0] + 70), min(255, colour[1] + 60),
                            min(255, colour[2] + 60)), points, 2)
    for _ in range(3):                                    # craters
        cx = rng.uniform(centre - radius / 2, centre + radius / 2)
        cy = rng.uniform(centre - radius / 2, centre + radius / 2)
        pygame.draw.circle(s, (colour[0] - 18, colour[1] - 14, colour[2] - 12),
                           (int(cx), int(cy)), int(rng.uniform(3, size / 8)))
    return s


def make_gem():
    s = new_surface(26, 26)
    pygame.draw.polygon(s, (90, 220, 255), [(13, 1), (25, 13), (13, 25), (1, 13)])
    pygame.draw.polygon(s, (230, 250, 255), [(13, 1), (25, 13), (13, 25), (1, 13)], 2)
    pygame.draw.polygon(s, (255, 255, 255), [(13, 5), (19, 13), (13, 15), (7, 13)])
    return s


# ---------------------------------------------------------------- sounds
def write_wav(name, samples):
    with wave.open(os.path.join(SOUND_DIR, name + ".wav"), "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        data = bytearray()
        for v in samples:
            v = max(-1.0, min(1.0, v))
            data += struct.pack("<h", int(v * 32767 * 0.55))
        f.writeframes(bytes(data))


def tone(freq, dur, shape="sine", sweep=0.0, vol=1.0):
    """One note. `sweep` slides the pitch up (positive) or down (negative)."""
    n = int(RATE * dur)
    out, phase = [], 0.0
    for i in range(n):
        phase += 2 * math.pi * freq * (1 + sweep * i / n) / RATE
        if shape == "square":
            v = 1.0 if math.sin(phase) > 0 else -1.0
        elif shape == "saw":
            v = 2 * ((phase / (2 * math.pi)) % 1.0) - 1
        else:
            v = math.sin(phase)
        out.append(v * (1 - i / n) * vol)          # fade out over the note
    return out


def noise(dur, vol=1.0):
    n = int(RATE * dur)
    rng = random.Random(4)
    out, prev = [], 0.0
    for i in range(n):
        prev = prev * 0.85 + rng.uniform(-1, 1) * 0.15
        out.append(prev * (1 - i / n) * vol)
    return out


def mix(a, b):
    length = max(len(a), len(b))
    a = a + [0.0] * (length - len(a))
    b = b + [0.0] * (length - len(b))
    return [x + y for x, y in zip(a, b)]


def join(*parts):
    out = []
    for p in parts:
        out.extend(p)
    return out


def make_sounds():
    write_wav("shoot", tone(760, 0.10, "square", sweep=-0.5, vol=0.35))
    write_wav("boom", mix(noise(0.35, 0.7), tone(150, 0.3, "saw", sweep=-0.6, vol=0.4)))
    write_wav("gem", join(tone(660, 0.08, "sine", vol=0.4),
                          tone(880, 0.08, "sine", vol=0.4),
                          tone(1320, 0.14, "sine", vol=0.4)))
    write_wav("hurt", mix(tone(220, 0.35, "square", sweep=-0.6, vol=0.4), noise(0.3, 0.35)))
    write_wav("gameover", join(tone(440, 0.2, "sine", vol=0.4),
                               tone(370, 0.2, "sine", vol=0.4),
                               tone(294, 0.5, "sine", vol=0.45)))


def main():
    pygame.init()
    os.makedirs(IMAGE_DIR, exist_ok=True)
    os.makedirs(SOUND_DIR, exist_ok=True)
    save(make_ship(), "ship")
    save(make_bullet(), "bullet")
    save(make_asteroid(64, (120, 105, 95), 1), "asteroid_big")
    save(make_asteroid(36, (140, 120, 105), 2), "asteroid_small")
    save(make_gem(), "gem")
    make_sounds()
    pygame.quit()
    print("Assets rebuilt.")


if __name__ == "__main__":
    main()
