"""Shared layout for the snow sniper scene (pure functions, safe to import)."""
import math
from mathutils import Vector, noise

SUN_DIR = Vector((-0.92, 0.30, 0.15)).normalized()   # from scene towards the sun (Simo's left, slightly ahead, ~8.4 deg up)
ENEMY = Vector((-8.0, 246.0, 0.0))                     # enemy prone spot (z from height())
MOUND_Y = 0.80


def height(x, y):
    """Ground height in metres (near patch; the far patch sits 2 cm lower)."""
    h = 0.0
    h += 1.4 * noise.noise(Vector((x / 90.0, y / 90.0, 0.3)))
    h += 0.5 * noise.noise(Vector((x / 30.0, y / 30.0, 1.7)))
    t = min(max((y - 120.0) / 120.0, 0.0), 1.0)
    h += 3.2 * (t * t * (3 - 2 * t))
    d2 = x * x + (y + 0.6) ** 2
    h -= 0.18 * math.exp(-d2 / 6.0)
    mx, my = x / 0.95, (y - MOUND_Y) / 0.42
    h += 0.24 * math.exp(-(mx * mx + my * my))
    h += 0.03 * noise.noise(Vector((x / 1.7, y / 0.9, 4.2)))
    return h


def ground_z(x, y):
    """Visible ground height (near patch inside +-8 m of Simo, far patch outside)."""
    if abs(x) < 7.5 and abs(y + 0.5) < 7.5:
        return height(x, y)
    return height(x, y) - 0.02
