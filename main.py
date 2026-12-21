import os
import sys

import cv2
import numpy as np
import pygame
from getpass import getpass




PASSWORD = "rehan123"   # change this to your own

for attempt in range(3):
    if getpass("Enter password: ") == PASSWORD:
        print("Access granted!")
        break
    print("Wrong password!")
else:
    sys.exit("Too many wrong attempts.")
# ========== SETTINGS ==========
VIDEO_PATH = "input.mp4"
SPEED = 0.4        # 1.0 = normal, 0.4 = slow, 0.2 = very slow
MAX_COLS = 240     # more = more detail
FONT_SIZE = 8      # smaller = more characters fit
CONTRAST = 1.3     # higher = darker shadows
ASCII_CHARS = " .:-=+*#%@"
BACKGROUND = (5, 7, 14)
SATURATION = 1.4   # higher = stronger colour
BRIGHTNESS = 1.3   # higher = brighter

# Stop Windows display scaling from blurring or cropping the window
if sys.platform == "win32":
    import ctypes
    ctypes.windll.user32.SetProcessDPIAware()
os.environ["SDL_VIDEO_CENTERED"] = "1"

cap = cv2.VideoCapture(VIDEO_PATH)
if not cap.isOpened():
    sys.exit("ERROR: Cannot open input.mp4")

fps = cap.get(cv2.CAP_PROP_FPS) or 30
video_w = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
video_h = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)

pygame.init()
info = pygame.display.Info()
win_w = info.current_w - 40
win_h = info.current_h - 120   # room for title bar and taskbar
screen = pygame.display.set_mode((win_w, win_h))
pygame.display.set_caption("ASCII EYES ENGINE")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Consolas", FONT_SIZE, bold=True)
char_w = font.size("M")[0]
char_h = font.get_linesize()

# Fit the picture inside the window without stretching it
cols = min(MAX_COLS, win_w // char_w)
rows = int(cols * char_w * video_h / (video_w * char_h))
if rows * char_h > win_h:
    rows = win_h // char_h
    cols = int(rows * char_h * video_w / (video_h * char_w))
cols, rows = max(cols, 1), max(rows, 1)

# Center it
off_x = (win_w - cols * char_w) // 2
off_y = (win_h - rows * char_h) // 2

glyphs = {}  # drawn characters, saved for reuse


def glyph(i, color):
    key = (i, color)
    if key not in glyphs:
        glyphs[key] = font.render(ASCII_CHARS[i], True, color)
    return glyphs[key]


clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))


def process(frame):
    """Return a character number and an RGB colour for every cell."""
    small = cv2.resize(frame, (cols, rows), interpolation=cv2.INTER_AREA)

    # Characters come from a sharpened grayscale copy
    gray = clahe.apply(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY))
    blur = cv2.GaussianBlur(gray, (0, 0), 1.0)
    gray = cv2.addWeighted(gray, 1.8, blur, -0.8, 0)
    idx = ((gray / 255.0) ** CONTRAST * (len(ASCII_CHARS) - 1)).round()

    # Colours come from the video itself
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * SATURATION, 0, 255)
    hsv[..., 2] = np.clip(hsv[..., 2] * BRIGHTNESS + 30, 0, 255)
    rgb = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    rgb = rgb // 32 * 32 + 16   # fewer shades = faster drawing

    return idx.astype(int).tolist(), rgb.tolist()


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    ret, frame = cap.read()
    if not ret:  # restart the video
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        continue

    screen.fill(BACKGROUND)
    indices, colors = process(frame)
    screen.blits([
        (glyph(i, tuple(colors[y][x])), (off_x + x * char_w, off_y + y * char_h))
        for y, row in enumerate(indices)
        for x, i in enumerate(row)
        if i > 0
    ], doreturn=False)

    pygame.display.flip()
    clock.tick(fps * SPEED)

cap.release()
pygame.quit()