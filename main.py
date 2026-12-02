"""
Marvel Fire VFX - Real-Time Hand Gesture Magic System
Python | OpenCV | MediaPipe | NumPy

Controls
  Q / ESC : quit          W : toggle Scarlet Witch mode (red fire)
  V : toggle Mind Stone   H : toggle HUD        S : save screenshot
"""
import argparse
import os
import time

import cv2
import mediapipe as mp
import numpy as np

from effects import VFXEngine
from gestures import GestureSmoother, HandState, classify

WINDOW = "Marvel Fire VFX"


def parse_args():
    ap = argparse.ArgumentParser(description="Marvel Fire VFX - hand gesture magic")
    ap.add_argument("--camera", type=int, default=0, help="webcam index (default 0)")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--scarlet", action="store_true", help="start in Scarlet Witch mode")
    ap.add_argument("--no-vision", action="store_true", help="disable the Mind Stone")
    ap.add_argument("--complexity", type=int, default=0, choices=(0, 1), help="hand model: 0 fast, 1 accurate")
    return ap.parse_args()


def open_camera(index, w, h):
    cap = cv2.VideoCapture(index, cv2.CAP_DSHOW) if os.name == "nt" else cv2.VideoCapture(index)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
    return cap


def extract_hands(res, w, h, smoother):
    hands, used = [], set()
    if not res.multi_hand_landmarks:
        return hands
    for i, lm in enumerate(res.multi_hand_landmarks):
        label = res.multi_handedness[i].classification[0].label if res.multi_handedness else str(i)
        key = label + "2" if label in used else label
        used.add(key)
        pts = np.array([[p.x * w, p.y * h] for p in lm.landmark], dtype=np.float32)
        hands.append(HandState(key, pts, smoother.update(key, classify(pts))))
    return hands


def extract_face(res, w, h):
    if not res.multi_face_landmarks:
        return None
    lm = res.multi_face_landmarks[0].landmark
    return {i: np.array([lm[i].x * w, lm[i].y * h], dtype=np.float64) for i in (10, 168, 234, 454)}


def text(img, s, pos, scale=0.6, color=(255, 255, 255), thick=1):
    cv2.putText(img, s, (pos[0] + 1, pos[1] + 1), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), thick + 2, cv2.LINE_AA)
    cv2.putText(img, s, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, color, thick, cv2.LINE_AA)


def draw_hud(img, fps, engine, hands):
    h, w = img.shape[:2]
    text(img, "MARVEL FIRE VFX", (16, 32), 0.9, (0, 200, 255), 2)
    text(img, f"FPS: {fps:5.1f}", (16, 62), 0.6, (0, 255, 120))
    text(img, f"Mode: {engine.pal['name']}   Mind Stone: {'ON' if engine.vision else 'OFF'}", (16, 88), 0.55)
    for i, hd in enumerate(hands):
        text(img, f"{hd.key}: {hd.gesture}", (16, 114 + i * 24), 0.55, (0, 200, 255))
    help_ = "OPEN palm: charge ring | FIST: fireball | PEACE: Wanda chaos | POINT: Mind beam | 2 palms: link | 2 fists: shockwave"
    text(img, help_, (16, h - 40), 0.5, (230, 230, 230))
    text(img, "[W] Scarlet mode  [V] Mind Stone  [H] HUD  [S] screenshot  [Q] quit", (16, h - 16), 0.5, (230, 230, 230))


def main():
    args = parse_args()
    cap = open_camera(args.camera, args.width, args.height)
    if not cap.isOpened():
        raise SystemExit("Could not open webcam. Try --camera 1, and close other apps using the camera.")

    ok, frame = cap.read()
    if not ok:
        raise SystemExit("Webcam opened but returned no frames.")
    h, w = frame.shape[:2]

    mp_hands, mp_face = mp.solutions.hands, mp.solutions.face_mesh
    hands_det = mp_hands.Hands(max_num_hands=2, model_complexity=args.complexity,
                               min_detection_confidence=0.6, min_tracking_confidence=0.5)
    face_det = mp_face.FaceMesh(max_num_faces=1, refine_landmarks=False,
                                min_detection_confidence=0.5, min_tracking_confidence=0.5)

    engine = VFXEngine(w, h, scarlet=args.scarlet, vision=not args.no_vision)
    smoother = GestureSmoother(3)
    show_hud, fps, last = True, 0.0, time.perf_counter()
    cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
    os.makedirs("screenshots", exist_ok=True)

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)  # mirror view

        now = time.perf_counter()
        dt = min(0.05, now - last)
        fps = 0.9 * fps + 0.1 * (1.0 / max(1e-6, now - last)) if fps else 1.0 / max(1e-6, now - last)
        last = now

        small = cv2.resize(frame, (640, int(640 * h / w)))
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        hres = hands_det.process(rgb)
        fres = face_det.process(rgb) if engine.vision else None
        rgb.flags.writeable = True

        hands = extract_hands(hres, w, h, smoother)
        face = extract_face(fres, w, h) if fres else None

        engine.update(hands, face, dt)
        out = engine.render(frame)
        if show_hud:
            draw_hud(out, fps, engine, hands)
        cv2.imshow(WINDOW, out)

        k = cv2.waitKey(1) & 0xFF
        if k in (27, ord("q")):
            break
        elif k == ord("w"):
            engine.scarlet = not engine.scarlet
        elif k == ord("v"):
            engine.vision = not engine.vision
            if not engine.vision:
                engine.stone = None
        elif k == ord("h"):
            show_hud = not show_hud
        elif k == ord("s"):
            path = os.path.join("screenshots", time.strftime("vfx_%Y%m%d_%H%M%S.png"))
            cv2.imwrite(path, out)
            print("Saved", path)

    cap.release()
    hands_det.close()
    face_det.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
