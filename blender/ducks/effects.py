"""effects.py: what only the duck film needs on finished pictures: light that falls off with depth while the camera is under water in scene s6, and the sheet of foam when it comes up through the surface.
story3d.py loads this file by itself. picture(x, scene, f) gets the picture as numbers 0..255 before the colour step; no_blur and show_previous are questions per picture."""
import json, os
import numpy as np, finish
TK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tracks_s6.json"))); CROSS = TK["cross"]          # the picture where the lens leaves the water, and how high the camera is in every picture


def picture(x, scene, f):
    if scene != "s6": return x
    if f < CROSS: z = min(1., max(0., (TK["z"][f - 1] + 7) / 7)); y = np.linspace(0, 1, x.shape[0], dtype="f4")[:, None, None]; u = y ** 1.25; x = x * ((np.array((1.06, 1.12, 1.10), "f4") + .06 * z) * (1 - u) + (np.array((.70, .78, .84), "f4") + .14 * z) * u)          # bright at the top, dark at the bottom
    return finish.foam(x, f - CROSS, True) if -3 <= f - CROSS <= 3 else x


def no_blur(scene, f): return scene == "s6" and CROSS - 2 <= f <= CROSS - 1
def show_previous(scene, f): return scene == "s6" and f == CROSS - 1          # the camera sits in the water line: the picture before is shown under the foam
