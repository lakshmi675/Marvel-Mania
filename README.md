# Marvel Fire VFX - Real-Time Hand Gesture Magic System

Python | OpenCV | MediaPipe | NumPy

## Quick start

Needs Python 3.9 - 3.12 (MediaPipe 0.10.14 does not support 3.13 yet) and a webcam.

**Windows (PowerShell / CMD)**
```
cd Marvel_Fire_VFX
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
(or just double-click `run.bat`)

**macOS / Linux**
```
cd Marvel_Fire_VFX
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```
(or `./run.sh`)

## Gestures

| Gesture                        | Effect                                                          |
|--------------------------------|-----------------------------------------------------------------|
| Open palm (hold)               | Charges a rotating runic energy ring - hold longer = bigger     |
| Fist (after charging)          | Casts a fireball in the direction of your hand/motion           |
| Peace sign (index + middle)    | **Wanda Maximoff** chaos magic: scarlet swirls, hex sigils, bolts |
| Both palms open                | Energy link - lightning arcs between hands                      |
| Both fists together            | **Chaos shockwave** - Scarlet Witch reality-warp blast          |
| Pointing finger                | **Vision's Mind Stone beam** fires from the forehead gem        |

The **Mind Stone** sits on your forehead via MediaPipe Face Mesh and pulses/glows.

## Keys

`W` Scarlet Witch mode (fire turns crimson) - `V` Mind Stone on/off - `H` HUD - `S` screenshot - `Q`/`Esc` quit

## Options

```
python main.py --camera 1          # use another webcam
python main.py --width 960 --height 540   # lower res for more FPS
python main.py --scarlet           # start in Scarlet Witch mode
python main.py --no-vision         # disable Mind Stone / face tracking
python main.py --complexity 1      # more accurate hand model (slower)
```

## Files

- `main.py` - webcam loop, MediaPipe, HUD
- `gestures.py` - rotation-invariant gesture classifier + smoothing
- `effects.py` - fire ring, fireball, Wanda chaos magic, Mind Stone, glow compositing
- `particles.py` - particle system

## Troubleshooting

- Black window / no camera: try `--camera 1`, close Zoom/Teams/browser tabs using the camera. On macOS grant camera permission to your terminal.
- Low FPS: use `--width 960 --height 540`, good lighting helps tracking too.
- `mp.solutions` error: make sure you installed from `requirements.txt` (MediaPipe 0.10.14).
