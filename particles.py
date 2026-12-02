"""Lightweight particle system drawn onto an additive glow layer."""
import math
import random

import cv2


class ParticleSystem:
    def __init__(self, max_particles=1200):
        self.max = max_particles
        self.p = []  # [x, y, vx, vy, life, max_life, size, color, drag, gravity]

    def emit(self, x, y, vx, vy, life, size, color, drag=0.92, gravity=0.0):
        if len(self.p) < self.max:
            self.p.append([x, y, vx, vy, life, life, size, color, drag, gravity])

    def burst(self, x, y, n, speed, life, size, colors, gravity=0.0, drag=0.94):
        for _ in range(n):
            a = random.uniform(0, math.tau)
            s = random.uniform(0.2, 1.0) * speed
            self.emit(
                x, y, math.cos(a) * s, math.sin(a) * s,
                random.uniform(life * 0.5, life), random.uniform(size * 0.5, size),
                random.choice(colors), drag, gravity,
            )

    def update(self, dt):
        alive = []
        for q in self.p:
            q[4] -= dt
            if q[4] <= 0:
                continue
            k = q[8] ** (dt * 60.0)
            q[2] *= k
            q[3] = q[3] * k + q[9] * dt
            q[0] += q[2] * dt
            q[1] += q[3] * dt
            alive.append(q)
        self.p = alive

    def draw(self, layer):
        for x, y, _vx, _vy, life, max_life, size, color, _d, _g in self.p:
            f = life / max_life
            c = (int(color[0] * f), int(color[1] * f), int(color[2] * f))
            r = max(1, int(size * (0.4 + 0.6 * f)))
            cv2.circle(layer, (int(x), int(y)), r, c, -1, cv2.LINE_AA)
