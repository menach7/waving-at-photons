"""The pictures on the home page, one for each lesson folder: the inside of an <svg viewBox="0 0 240 150">.

They are drawn path by path in tiles/<name>.py, with the helpers in tiles/kit.py; the style, light in a dark room, is described in notes/kit.md.
A picture can also be a few hand-written shapes:

    PICTURES["my-lesson"] = '<circle cx="120" cy="75" r="45" fill="var(--p)"/>'
"""
from importlib import import_module

PICTURES = {}
for name in ("electron", "atom", "nucleus", "spin", "magnet", "light", "ring", "laser", "signal", "sound"):
    PICTURES.update(import_module("tiles." + name).PICTURES)
