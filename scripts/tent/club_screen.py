"""The party picture for the tent's screen: rings of light."""
import os
import numpy as np
from PIL import Image, ImageFilter
W, H = 1600, 900
y, x = np.mgrid[0:H, 0:W].astype(float)
x = (x - W / 2) / H; y = (y - H * 0.5) / H
r = np.hypot(x, y); a = np.arctan2(y, x)
img = np.zeros((H, W, 3))
pink, blue, amber = np.array([1, .06, .5]), np.array([.1, .25, 1]), np.array([1, .5, .12])
for i in range(9):
    R = .09 + i * .115
    w = .010 + .004 * i
    wob = R + .012 * np.sin(a * (5 + i) + i * 1.3)
    line = np.exp(-((r - wob) / w) ** 2)
    glow = np.exp(-np.abs(r - wob) / .045) * .28
    mix = (np.sin(a + i * .9) + 1) / 2
    col = pink * mix[..., None] + blue * (1 - mix[..., None])
    if i % 4 == 0: col = col * .4 + amber * .6
    img += (line + glow)[..., None] * col * (1.05 - i * .06)
rays = np.clip(np.sin(a * 22) - .82, 0, 1) * 2.2 * np.clip(r - .1, 0, 1)
img += rays[..., None] * (blue * .5 + pink * .5) * .5
img += np.exp(-(r / .055) ** 2)[..., None]
Image.fromarray((np.clip(img, 0, 1) ** .8 * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.8)).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "screens/club.png"))
