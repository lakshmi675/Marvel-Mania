"""All visual effects: fire ring, fireball, Wanda chaos magic, Vision's Mind Stone."""
import math
import random

import cv2
import numpy as np

from gestures import FIST, OPEN, PEACE, POINT
from particles import ParticleSystem

# ---- Palettes (BGR) ---------------------------------------------------------
FIRE = dict(name="FIRE", core=(215, 250, 255), hot=(40, 220, 255), mid=(0, 130, 255), outer=(0, 45, 220))
SCARLET = dict(name="SCARLET WITCH", core=(240, 225, 255), hot=(130, 90, 255), mid=(50, 25, 235), outer=(20, 0, 150))
MIND = dict(name="MIND STONE", core=(210, 255, 255), hot=(0, 230, 255), mid=(0, 185, 250), outer=(0, 110, 200))


def scale(col, f):
    return tuple(min(255, int(c * f)) for c in col)


def _ip(p):
    return int(p[0]), int(p[1])


# ---- Drawing helpers --------------------------------------------------------
def glow_orb(layer, c, r, pal, flicker=0.0):
    """Layered orb: dim outer halo -> bright white-hot core."""
    for sc, key, mul in ((1.7, "outer", 0.55), (1.25, "mid", 0.8), (0.9, "hot", 1.0), (0.5, "core", 1.0)):
        rr = max(1, int(r * sc * (1 + flicker * random.uniform(-1, 1))))
        cv2.circle(layer, _ip(c), rr, scale(pal[key], mul), -1, cv2.LINE_AA)


def lightning(layer, p1, p2, color, core, segs=12, jitter=18.0, thick=2):
    p1 = np.asarray(p1, float)
    p2 = np.asarray(p2, float)
    d = p2 - p1
    length = np.linalg.norm(d) + 1e-6
    n = np.array([-d[1], d[0]]) / length
    pts = [p1]
    for i in range(1, segs):
        t = i / segs
        pts.append(p1 + d * t + n * random.uniform(-1, 1) * jitter * math.sin(math.pi * t))
    pts.append(p2)
    arr = np.array(pts, np.int32).reshape(-1, 1, 2)
    cv2.polylines(layer, [arr], False, color, thick + 3, cv2.LINE_AA)
    cv2.polylines(layer, [arr], False, core, max(1, thick - 1), cv2.LINE_AA)


def draw_fire_ring(layer, c, radius, charge, t, pal):
    """Rotating runic energy ring that grows as the palm charges."""
    ci = _ip(c)
    th = max(2, int(2 + 4 * charge))
    R = int(radius)
    for i in range(3):
        start = math.degrees(t * 2.4) * (1 if i % 2 == 0 else -1) + i * 120
        sweep = 70 + 90 * charge
        cv2.ellipse(layer, ci, (R, R), 0, start, start + sweep, pal["hot"], th, cv2.LINE_AA)
    cv2.circle(layer, ci, int(radius * 0.82), pal["outer"], max(1, th - 2), cv2.LINE_AA)
    cv2.circle(layer, ci, int(radius * 1.18), scale(pal["mid"], 0.7), 1, cv2.LINE_AA)
    n = 24
    for k in range(n):
        a = math.tau * k / n + t * 0.8
        r1 = radius * 1.08
        r2 = radius * (1.15 + 0.06 * math.sin(t * 6 + k))
        cv2.line(layer,
                 (int(c[0] + math.cos(a) * r1), int(c[1] + math.sin(a) * r1)),
                 (int(c[0] + math.cos(a) * r2), int(c[1] + math.sin(a) * r2)),
                 pal["mid"], 1, cv2.LINE_AA)
    glow_orb(layer, c, radius * 0.25 * charge + 3, pal, flicker=0.1)


def hex_sigil(layer, c, r, rot, color, th=2):
    """Hexagram - Wanda's chaos-magic sigil."""
    for off in (0.0, math.pi / 3):
        pts = [(c[0] + r * math.cos(rot + off + k * math.tau / 3),
                c[1] + r * math.sin(rot + off + k * math.tau / 3)) for k in range(3)]
        cv2.polylines(layer, [np.array(pts, np.int32).reshape(-1, 1, 2)], True, color, th, cv2.LINE_AA)
    cv2.circle(layer, _ip(c), int(r), color, 1, cv2.LINE_AA)


def chaos_wisps(layer, c, sc, t, pal, strength):
    """Swirling scarlet tendrils spiralling out of the palm."""
    n = 7
    j = np.arange(36)
    for k in range(n):
        ang = t * 2.6 * (1 if k % 2 else -1) + k * math.tau / n + j * 0.19
        rad = sc * (0.25 + j * 0.045) * (1 + 0.18 * np.sin(t * 7 + k * 1.7 + j * 0.4)) * strength
        pts = np.stack([c[0] + np.cos(ang) * rad, c[1] + np.sin(ang) * rad], 1).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(layer, [pts], False, pal["mid"], 5, cv2.LINE_AA)
        cv2.polylines(layer, [pts], False, pal["hot"], 2, cv2.LINE_AA)


def draw_mind_stone_glow(layer, c, r, t, intensity):
    pulse = 0.5 + 0.5 * math.sin(t * 3.0)
    ci = _ip(c)
    cv2.circle(layer, ci, int(r * 3.2), scale(MIND["outer"], 0.35 * intensity), -1, cv2.LINE_AA)
    cv2.circle(layer, ci, int(r * 2.2), scale(MIND["mid"], 0.55 * intensity), -1, cv2.LINE_AA)
    cv2.circle(layer, ci, int(r * 1.5), scale(MIND["hot"], 0.8 * intensity), -1, cv2.LINE_AA)
    for k in range(8):
        a = t * 0.9 + k * math.tau / 8
        r1, r2 = r * 1.3, r * (2.3 + 1.3 * pulse * intensity)
        cv2.line(layer, (int(c[0] + math.cos(a) * r1), int(c[1] + math.sin(a) * r1)),
                 (int(c[0] + math.cos(a) * r2), int(c[1] + math.sin(a) * r2)),
                 scale(MIND["hot"], 0.9), 1, cv2.LINE_AA)


def draw_mind_stone_gem(img, c, r, t):
    """Solid faceted gem painted on top of the final image."""
    pulse = 0.5 + 0.5 * math.sin(t * 3.0)
    pts = np.array([(c[0] + math.cos(math.radians(90 + k * 60)) * r * 0.9,
                     c[1] - math.sin(math.radians(90 + k * 60)) * r * 1.25) for k in range(6)], np.int32)
    cv2.fillPoly(img, [pts.reshape(-1, 1, 2)], scale((0, 205, 255), 0.85 + 0.15 * pulse), cv2.LINE_AA)
    for p in pts:
        cv2.line(img, _ip(c), tuple(int(v) for v in p), (140, 240, 255), 1, cv2.LINE_AA)
    cv2.polylines(img, [pts.reshape(-1, 1, 2)], True, (0, 150, 230), 2, cv2.LINE_AA)
    cv2.ellipse(img, (int(c[0] - r * 0.28), int(c[1] - r * 0.42)), (max(1, int(r * 0.22)), max(1, int(r * 0.12))),
                -30, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)


# ---- Objects ----------------------------------------------------------------
class Shockwave:
    def __init__(self, c, color, speed=900, life=0.9, th=8):
        self.c, self.color, self.speed, self.life, self.th, self.t = _ip(c), color, speed, life, th, 0.0

    def update(self, dt):
        self.t += dt

    @property
    def alive(self):
        return self.t < self.life

    def draw(self, layer):
        f = self.t / self.life
        r = max(1, int(self.t * self.speed))
        col = scale(self.color, 1 - f)
        cv2.circle(layer, self.c, r, col, max(1, int(self.th * (1 - f)) + 1), cv2.LINE_AA)
        cv2.circle(layer, self.c, max(1, int(r * 0.8)), scale(col, 0.6), 2, cv2.LINE_AA)


class Fireball:
    def __init__(self, pos, direction, power, pal):
        self.pos = np.array(pos, float)
        d = np.asarray(direction, float)
        self.dir = d / (np.linalg.norm(d) + 1e-6)
        self.speed = 650 + 500 * power
        self.r = 18 + 34 * power
        self.life = 1.6
        self.pal = pal
        self.dead = False

    def update(self, dt, ps, w, h):
        self.pos += self.dir * self.speed * dt
        self.r *= 1 + 0.55 * dt  # grows as it "flies toward the camera"
        self.life -= dt
        x, y = self.pos
        for _ in range(int(4 + self.r / 8)):
            a = random.uniform(0, math.tau)
            rr = random.uniform(0, self.r * 0.6)
            vel = -self.dir * self.speed * 0.25 + np.array([random.uniform(-60, 60), random.uniform(-60, 60)])
            ps.emit(x + math.cos(a) * rr, y + math.sin(a) * rr, vel[0], vel[1],
                    random.uniform(0.3, 0.8), random.uniform(2, 4 + self.r * 0.12),
                    self.pal[random.choice(("hot", "mid", "outer"))], 0.92, -30)
        m = self.r * 2
        if self.life <= 0 or x < -m or x > w + m or y < -m or y > h + m:
            self.dead = True

    def draw(self, layer):
        glow_orb(layer, self.pos, self.r, self.pal, flicker=0.12)


# ---- Engine -----------------------------------------------------------------
class VFXEngine:
    def __init__(self, w, h, scarlet=False, vision=True):
        self.w, self.h = w, h
        self.ps = ParticleSystem()
        self.fireballs, self.waves = [], []
        self.charge, self.chaos, self.prev = {}, {}, {}
        self.last_pos, self.vel, self.pending = {}, {}, {}
        self.hands = []
        self.t = 0.0
        self.scarlet = scarlet
        self.vision = vision
        self.stone, self.stone_r, self.stone_lost = None, 10.0, 0.0
        self.link = 0.0
        self.beam, self.beam_dir = 0.0, np.array([0.0, -1.0])
        self.flash = 0.0
        self.suppress = 0.0
        self.prev_both_fist = False

    @property
    def pal(self):
        return SCARLET if self.scarlet else FIRE

    # -- logic --
    def update(self, hands, face, dt):
        self.t += dt
        self.hands = hands
        pal = self.pal
        self.suppress = max(0.0, self.suppress - dt)
        self.flash = max(0.0, self.flash - dt * 2.0)

        # Mind Stone placement (forehead, between brow and hairline)
        if face is not None and self.vision:
            p10, p168 = face[10], face[168]
            target = p168 + (p10 - p168) * 0.62
            fw = float(np.hypot(*(face[234] - face[454])))
            r = max(7.0, fw * 0.05)
            if self.stone is None:
                self.stone, self.stone_r = target.copy(), r
            else:
                self.stone = self.stone * 0.4 + target * 0.6
                self.stone_r = self.stone_r * 0.7 + r * 0.3
            self.stone_lost = 0.0
        else:
            self.stone_lost += dt
            if self.stone_lost > 0.25:
                self.stone = None

        # Two-fist Chaos Shockwave
        both_fist = len(hands) == 2 and all(h.gesture == FIST for h in hands)
        if both_fist and not self.prev_both_fist:
            mid = (hands[0].palm + hands[1].palm) / 2
            self.waves.append(Shockwave(mid, SCARLET["hot"], 1100, 1.0, 12))
            self.waves.append(Shockwave(mid, SCARLET["mid"], 800, 1.2, 8))
            self.ps.burst(mid[0], mid[1], 120, 700, 1.0, 5, [SCARLET["hot"], SCARLET["mid"], SCARLET["core"]])
            self.flash = 0.6
            self.pending.clear()
            self.suppress = 0.5
        self.prev_both_fist = both_fist

        keys = set()
        for h in hands:
            keys.add(h.key)
            g = h.gesture
            prev = self.prev.get(h.key, "NONE")
            ch = self.charge.get(h.key, 0.0)

            last = self.last_pos.get(h.key)
            if last is not None and dt > 0:
                self.vel[h.key] = self.vel.get(h.key, np.zeros(2)) * 0.7 + (h.palm - last) / dt * 0.3
            self.last_pos[h.key] = h.palm.copy()

            # Fist (edge-triggered) -> cast fireball after a tiny delay (lets us detect 2-fist combo)
            if g == FIST and prev != FIST and not both_fist and self.suppress <= 0:
                self.pending[h.key] = [0.08, max(0.35, ch)]

            if g == OPEN:
                ch = min(1.0, ch + dt * 0.9)
            elif g == FIST:
                ch = 0.0
            else:
                ch = max(0.0, ch - dt * 1.2)
            self.charge[h.key] = ch

            # ring embers
            if ch > 0.05:
                R = h.size * (0.9 + 1.1 * ch)
                for _ in range(int(2 + 8 * ch)):
                    a = random.uniform(0, math.tau)
                    px, py = h.palm[0] + math.cos(a) * R, h.palm[1] + math.sin(a) * R
                    sp = random.uniform(30, 120)
                    self.ps.emit(px, py, -math.sin(a) * sp, math.cos(a) * sp - 40,
                                 random.uniform(0.4, 0.9), random.uniform(1.5, 3.5),
                                 pal[random.choice(("hot", "mid", "core"))], 0.93, -60)

            # Wanda chaos magic (peace sign)
            c = self.chaos.get(h.key, 0.0)
            c += ((1.0 if g == PEACE else 0.0) - c) * min(1.0, dt * 6)
            self.chaos[h.key] = c
            if c > 0.1:
                for _ in range(int(3 + 6 * c)):
                    a = random.uniform(0, math.tau)
                    sp = random.uniform(40, 220)
                    self.ps.emit(h.palm[0], h.palm[1], math.cos(a) * sp, math.sin(a) * sp,
                                 random.uniform(0.4, 1.0), random.uniform(2, 5),
                                 SCARLET[random.choice(("hot", "mid", "core"))], 0.93)

            self.prev[h.key] = g

        for k in list(self.charge):
            if k not in keys:
                self.charge[k] = max(0.0, self.charge[k] - dt * 1.5)
                self.chaos[k] = max(0.0, self.chaos.get(k, 0.0) - dt * 3)

        # pending fireballs
        for k in list(self.pending):
            timer, power = self.pending[k]
            hand = next((x for x in hands if x.key == k), None)
            if hand is None:
                del self.pending[k]
                continue
            timer -= dt
            if timer <= 0:
                if hand.gesture == FIST:
                    self.cast(hand, power)
                del self.pending[k]
            else:
                self.pending[k][0] = timer

        # Two open palms -> energy link
        open_hands = [h for h in hands if h.gesture == OPEN]
        linked = len(open_hands) == 2
        self.link += ((1.0 if linked else 0.0) - self.link) * min(1.0, dt * 4)
        if self.link > 0.2 and linked:
            mid = (open_hands[0].palm + open_hands[1].palm) / 2
            for _ in range(4):
                a = random.uniform(0, math.tau)
                sp = random.uniform(40, 160)
                self.ps.emit(mid[0], mid[1], math.cos(a) * sp, math.sin(a) * sp,
                             random.uniform(0.3, 0.8), random.uniform(2, 4), pal["hot"], 0.92)

        # Mind Stone beam (pointing finger)
        pointer = next((h for h in hands if h.gesture == POINT), None)
        if pointer is not None and self.stone is not None:
            d = pointer.pts[8] - pointer.pts[5]
            self.beam_dir = d / (np.linalg.norm(d) + 1e-6)
            self.beam += (1.0 - self.beam) * min(1.0, dt * 8)
        else:
            self.beam += (0.0 - self.beam) * min(1.0, dt * 8)

        # Mind Stone ambient sparkles
        if self.stone is not None and random.random() < 0.35:
            a = random.uniform(0, math.tau)
            self.ps.emit(self.stone[0] + math.cos(a) * self.stone_r, self.stone[1] + math.sin(a) * self.stone_r,
                         random.uniform(-20, 20), random.uniform(-70, -20), random.uniform(0.5, 1.0),
                         random.uniform(1.5, 3), MIND["hot"], 0.95)

        # world objects
        for f in self.fireballs:
            f.update(dt, self.ps, self.w, self.h)
            if f.dead and -f.r < f.pos[0] < self.w + f.r and -f.r < f.pos[1] < self.h + f.r:
                self.explode(f)
        self.fireballs = [f for f in self.fireballs if not f.dead]
        for wv in self.waves:
            wv.update(dt)
        self.waves = [wv for wv in self.waves if wv.alive]
        self.ps.update(dt)

    def cast(self, hand, power):
        v = self.vel.get(hand.key, np.zeros(2))
        d = v if np.linalg.norm(v) > 350 else hand.pts[9] - hand.pts[0]
        self.fireballs.append(Fireball(hand.palm.copy(), d, power, self.pal))
        self.ps.burst(hand.palm[0], hand.palm[1], 30, 350, 0.5, 4, [self.pal["hot"], self.pal["core"]])

    def explode(self, fb):
        x, y = fb.pos
        self.ps.burst(x, y, 90, 450, 0.9, 6, [fb.pal["core"], fb.pal["hot"], fb.pal["mid"], fb.pal["outer"]], gravity=60)
        self.waves.append(Shockwave((x, y), fb.pal["hot"], 500, 0.5, 6))

    # -- rendering --
    def render(self, frame):
        h, w = frame.shape[:2]
        layer = np.zeros_like(frame)
        pal, t = self.pal, self.t

        for hd in self.hands:
            ch = self.charge.get(hd.key, 0.0)
            if ch > 0.03:
                draw_fire_ring(layer, hd.palm, hd.size * (0.9 + 1.1 * ch), ch, t, pal)

            c = self.chaos.get(hd.key, 0.0)
            if c > 0.03:
                sc = hd.size * 1.5
                chaos_wisps(layer, hd.palm, sc, t, SCARLET, c)
                hex_sigil(layer, hd.palm, sc * 0.95 * c, t * 1.5, SCARLET["hot"], 2)
                hex_sigil(layer, hd.palm, sc * 0.55 * c, -t * 2.2, SCARLET["core"], 1)
                glow_orb(layer, hd.palm, hd.size * 0.3 * c, SCARLET, flicker=0.15)
                for tip, pip in ((8, 6), (12, 10)):
                    d = hd.pts[tip] - hd.pts[pip]
                    d = d / (np.linalg.norm(d) + 1e-6)
                    for _ in range(2):
                        end = hd.pts[tip] + d * hd.size * random.uniform(0.8, 2.0) * c \
                              + np.random.uniform(-25, 25, 2) * c
                        lightning(layer, hd.pts[tip], end, SCARLET["mid"], SCARLET["core"], 8, 14, 2)

        open_hands = [x for x in self.hands if x.gesture == OPEN]
        if self.link > 0.03 and len(open_hands) == 2:
            a, b = open_hands[0].palm, open_hands[1].palm
            for _ in range(3):
                lightning(layer, a, b, pal["mid"], pal["core"], 14, 30 * self.link, 2)
            glow_orb(layer, (a + b) / 2, 10 + 28 * self.link, pal, flicker=0.15)

        for f in self.fireballs:
            f.draw(layer)
        for wv in self.waves:
            wv.draw(layer)

        # Mind Stone glow + beam
        if self.stone is not None:
            intensity = 0.75 + 0.25 * math.sin(t * 3) + 0.9 * self.beam
            draw_mind_stone_glow(layer, self.stone, self.stone_r, t, intensity)
            if self.beam > 0.03:
                diag = math.hypot(w, h) * 1.2
                end = self.stone + self.beam_dir * diag
                bw = self.stone_r * self.beam
                cv2.line(layer, _ip(self.stone), _ip(end), scale(MIND["outer"], 0.6), int(bw * 2.6) + 2, cv2.LINE_AA)
                cv2.line(layer, _ip(self.stone), _ip(end), scale(MIND["mid"], 0.9), int(bw * 1.6) + 1, cv2.LINE_AA)
                cv2.line(layer, _ip(self.stone), _ip(end), MIND["hot"], int(bw * 0.9) + 1, cv2.LINE_AA)
                cv2.line(layer, _ip(self.stone), _ip(end), MIND["core"], max(1, int(bw * 0.35)), cv2.LINE_AA)
                lightning(layer, self.stone, end, MIND["hot"], MIND["core"], 20, 12 * self.beam, 1)
                if random.random() < 0.8:
                    q = self.stone + self.beam_dir * random.uniform(0, diag * 0.6)
                    self.ps.emit(q[0], q[1], random.uniform(-60, 60), random.uniform(-60, 60), 0.4, 3, MIND["core"], 0.9)

        self.ps.draw(layer)

        # glow compositing (blur at 1/4 res for speed)
        small = cv2.resize(layer, (max(1, w // 4), max(1, h // 4)), interpolation=cv2.INTER_AREA)
        tight = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3), (w, h), interpolation=cv2.INTER_LINEAR)
        wide = cv2.resize(cv2.GaussianBlur(small, (0, 0), 9), (w, h), interpolation=cv2.INTER_LINEAR)
        out = cv2.add(frame, layer)
        out = cv2.addWeighted(out, 1.0, tight, 1.2, 0)
        out = cv2.addWeighted(out, 1.0, wide, 1.0, 0)

        if self.flash > 0:
            out = cv2.add(out, (int(40 * self.flash), int(30 * self.flash), int(200 * self.flash), 0))

        if self.stone is not None:
            draw_mind_stone_gem(out, self.stone, self.stone_r, t)
        return out
