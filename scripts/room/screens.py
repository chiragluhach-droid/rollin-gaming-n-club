"""The party lights on the room's screen. The golf course (golf.jpg) is cut from the golf picture of the games."""
import os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1600, 900
yy, xx = np.mgrid[0:H, 0:W].astype(float)
rng = np.random.default_rng(5)
r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H)
a = np.array([0.36, 0.05, 0.50]) * (1.15 - 1.1 * r)[..., None] + np.array([0.05, 0.01, 0.10])
cols = np.array([(0.62, 0.22, 1), (1, 0.25, 0.72), (0.42, 0.3, 1), (1, 0.62, 0.3), (0.85, 0.75, 1)])
for i in range(230):
    x, y, q = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(5, 44)
    d = np.hypot(xx - x, yy - y)
    disc = 1 / (1 + np.exp(np.clip((d - q) / 1.6, -40, 40))) * (0.6 + 0.4 * np.clip(d / q, 0, 1) ** 3)
    a += disc[..., None] * cols[rng.choice(5, p=(0.4, 0.2, 0.2, 0.1, 0.1))] * rng.uniform(0.15, 0.75)
Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).save(HERE + "/screens/party.jpg", quality=92)
