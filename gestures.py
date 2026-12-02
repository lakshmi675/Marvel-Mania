"""Hand gesture classification (rotation-invariant, works with any hand angle)."""
from collections import Counter, deque
from dataclasses import dataclass, field

import numpy as np

# (tip, pip) landmark indices of the four long fingers
FINGERS = {
    "index": (8, 6),
    "middle": (12, 10),
    "ring": (16, 14),
    "pinky": (20, 18),
}

OPEN, FIST, POINT, PEACE, NONE = "OPEN", "FIST", "POINT", "PEACE", "NONE"


def _dist(a, b):
    return float(np.hypot(a[0] - b[0], a[1] - b[1]))


def fingers_extended(pts):
    """A finger is 'extended' when its tip is farther from the wrist than its PIP joint."""
    wrist = pts[0]
    return {
        name: _dist(pts[tip], wrist) > _dist(pts[pip], wrist) * 1.12
        for name, (tip, pip) in FINGERS.items()
    }


def classify(pts):
    e = fingers_extended(pts)
    n = sum(e.values())
    if n == 4:
        return OPEN
    if n == 0:
        return FIST
    if e["index"] and not (e["middle"] or e["ring"] or e["pinky"]):
        return POINT
    if e["index"] and e["middle"] and not (e["ring"] or e["pinky"]):
        return PEACE
    return NONE


@dataclass
class HandState:
    key: str                 # "Left" / "Right"
    pts: np.ndarray          # 21x2 pixel coordinates
    gesture: str = NONE
    palm: np.ndarray = field(init=False)
    size: float = field(init=False)   # wrist -> middle-knuckle distance (hand scale)

    def __post_init__(self):
        self.palm = self.pts[[0, 5, 9, 13, 17]].mean(axis=0).astype(np.float64)
        self.size = max(20.0, _dist(self.pts[0], self.pts[9]))


class GestureSmoother:
    """Small majority vote so single noisy frames don't flicker the effects."""

    def __init__(self, n=3):
        self.n = n
        self.hist = {}

    def update(self, key, gesture):
        d = self.hist.setdefault(key, deque(maxlen=self.n))
        d.append(gesture)
        best, count = Counter(d).most_common(1)[0]
        return gesture if count == 1 else best
