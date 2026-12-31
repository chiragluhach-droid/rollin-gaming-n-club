"""
The film of the room turning by itself: python3 sway.py <folder with the renders> <out folder> <show|games|club>   (needs numpy, pillow, opencv, ffmpeg)
It goes from one side to the other and back in T seconds. The angles between the renders are worked out from how the picture moves.
"""
import math, os, subprocess, sys
import cv2
import numpy as np

T, FPS, MID, REACH, LEAD = 11, 30, 17, 15, 0.4  # the same numbers are in components/Inside.tsx


def flow(a, b):
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    d.setFinestScale(0); d.setVariationalRefinementIterations(8)
    g = [cv2.createCLAHE(4, (8, 8)).apply(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)) for x in (a, b)]
    return d.calc(g[0], g[1], None)


class Between:
    def __init__(self, read, count):
        self.read, self.count, self.kept = read, count, {}
        h, w = read(0).shape[:2]
        self.x, self.y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))

    def pair(self, i):
        if i not in self.kept:
            a, b = self.read(i), self.read(i + 1)
            self.kept = {i: (a, b, flow(a, b), flow(b, a))}
        return self.kept[i]

    def warp(self, im, f, k):
        return cv2.remap(im, self.x + f[..., 0] * k, self.y + f[..., 1] * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    def at(self, p):
        i = min(self.count - 2, int(p)); t = p - i
        a, b, ab, ba = self.pair(i)
        # bring both flows to the moment t, then pull each picture there
        A = self.warp(a, self.warp(ab, ab, -t), -t)
        B = self.warp(b, self.warp(ba, ba, -(1 - t)), -(1 - t))
        return cv2.addWeighted(A, 1 - t, B, t, 0)


def smooth(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


if __name__ == "__main__":
    src, out, what = sys.argv[1:4]
    n = len([f for f in os.listdir(src) if f.startswith("games-") and f.endswith("-soft.png")])
    room = {m: Between(lambda i, m=m: cv2.imread(f"{src}/{m}-{i:02d}-soft.png"), n) for m in ("games", "club") if what in (m, "show")}
    h, w = next(iter(room.values())).x.shape
    look = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-g", "60", "-movflags", "+faststart"]
    pipe = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
         "-filter_complex", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,split=3[a][b][c]",
         "-map", "[a]", "-c:v", "libsvtav1", "-preset", "5", "-crf", "42", *look, f"{out}/{what}-av1.mp4",
         "-map", "[b]", "-c:v", "libx265", "-preset", "slow", "-crf", "28", "-tag:v", "hvc1", "-x265-params", "log-level=error", *look, f"{out}/{what}-hevc.mp4",
         "-map", "[c]", "-c:v", "libx264", "-preset", "slow", "-crf", "26", *look, f"{out}/{what}.mp4"], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for k in range(T * FPS):
        t = k / FPS + LEAD  # LEAD to T + LEAD: the room is furthest to one side at 0 and T, to the other at T / 2
        at = MID - REACH * math.cos(2 * math.pi * t / T)
        # "show" goes out with the games and comes back as the club; the light changes while the room is nearly still
        club = {"games": 0, "club": 1}.get(what, smooth((t - T / 2 + LEAD) / (2 * LEAD)) - smooth((t - T + LEAD) / (2 * LEAD)))
        f = room["games"].at(at) if club == 0 else room["club"].at(at) if club == 1 else cv2.addWeighted(room["games"].at(at), 1 - club, room["club"].at(at), club, 0)
        pipe.stdin.write(f.tobytes())
    pipe.stdin.close()
    if pipe.wait():
        sys.exit("the film was not made")
    print(what, T * FPS, "frames")
