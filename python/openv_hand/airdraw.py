import math
import time
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from palette import PaletteManager

from pathlib import Path
from palette import COLOR_PALETTE, PaletteManager
from renderer import LandscapeRenderer



MODEL_PATH = str(Path(__file__).resolve().parent / "hand_landmarker.task")

# MediaPipe 손 관절 인덱스
WRIST = 0
INDEX_PIP, INDEX_TIP = 6, 8
MIDDLE_PIP, MIDDLE_TIP = 10, 12
RING_PIP, RING_TIP = 14, 16
PINKY_PIP, PINKY_TIP = 18, 20
PALM_CENTER = 9

BRUSH_SIZES = [6, 20, 44]
brush_idx = 1  # 기본 M (20px)

textures_dir = Path(__file__).resolve().parent / "assets" / "textures"
renderer = LandscapeRenderer(textures_dir, COLOR_PALETTE, auto_create_dummies=True)
last_rendered = None


def get_finger_states(hand_landmarks):
    return {
        "index": hand_landmarks[INDEX_TIP].y < hand_landmarks[INDEX_PIP].y,
        "middle": hand_landmarks[MIDDLE_TIP].y < hand_landmarks[MIDDLE_PIP].y,
        "ring": hand_landmarks[RING_TIP].y < hand_landmarks[RING_PIP].y,
        "pinky": hand_landmarks[PINKY_TIP].y < hand_landmarks[PINKY_PIP].y,
    }


def detect_mode(fingers):
    if not any(fingers.values()):
        return "ERASE"
    if fingers["index"] and not fingers["middle"]:
        return "DRAW"
    if fingers["index"] and fingers["middle"]:
        return "MOVE"
    return "MOVE"


def get_eraser_radius(hand_landmarks, frame_width, frame_height):
    wrist_x = hand_landmarks[WRIST].x * frame_width
    wrist_y = hand_landmarks[WRIST].y * frame_height
    palm_x = hand_landmarks[PALM_CENTER].x * frame_width
    palm_y = hand_landmarks[PALM_CENTER].y * frame_height
    palm_size = math.hypot(palm_x - wrist_x, palm_y - wrist_y)
    return int(np.clip(palm_size * 0.45, 16, 65))


hand_options = mp.tasks.vision.HandLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
    num_hands=1,
)
hand_landmarker = mp.tasks.vision.HandLandmarker.create_from_options(hand_options)

camera = cv2.VideoCapture(0)
if not camera.isOpened():
    print("웹캠을 열지 못했습니다.")
    raise SystemExit

start_time = time.monotonic()
last_timestamp_ms = -1

palette = PaletteManager(dwell_sec=0.28)
canvas = None
prev_point = None
line_thickness = 6


def clear_canvas():
    global prev_point
    if canvas is not None:
        canvas[:] = 0
    prev_point = None


while True:
    ok, frame_bgr = camera.read()
    if not ok:
        break

    frame_bgr = cv2.flip(frame_bgr, 1)
    frame_height, frame_width = frame_bgr.shape[:2]
    palette_rects = palette.build_rects(frame_width, frame_height)

    if canvas is None:
        canvas = np.zeros_like(frame_bgr)

    frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
    timestamp_ms = int((time.monotonic() - start_time) * 1000)
    if timestamp_ms <= last_timestamp_ms:
        timestamp_ms = last_timestamp_ms + 1
    last_timestamp_ms = timestamp_ms

    result = hand_landmarker.detect_for_video(mp_image, timestamp_ms)

    mode = "IDLE"
    hover_label = None
    hover_progress = 0.0

    if result.hand_landmarks:
        hand_landmarks = result.hand_landmarks[0]
        fingers = get_finger_states(hand_landmarks)
        mode = detect_mode(fingers)

        index_pt = (
            int(hand_landmarks[INDEX_TIP].x * frame_width),
            int(hand_landmarks[INDEX_TIP].y * frame_height),
        )
        palm_pt = (
            int(hand_landmarks[PALM_CENTER].x * frame_width),
            int(hand_landmarks[PALM_CENTER].y * frame_height),
        )

        in_palette = index_pt[1] <= palette.bar_bottom and mode in ("DRAW", "MOVE")
        if in_palette:
            prev_point = None
            hover_label, hover_progress = palette.update_selection(
                index_pt, palette_rects, clear_canvas
            )
            cv2.circle(frame_bgr, index_pt, 9, (255, 255, 255), 2)
        else:
            palette.reset_hover()
            current_thickness = BRUSH_SIZES[brush_idx]
            if mode == "DRAW":
                if prev_point is not None:
                    cv2.line(canvas, prev_point, index_pt, palette.active_color, current_thickness)
                prev_point = index_pt
                cv2.circle(frame_bgr, index_pt, max(4, current_thickness // 2), palette.active_color, 2)
            elif mode == "ERASE":
                prev_point = None
                radius = get_eraser_radius(hand_landmarks, frame_width, frame_height)
                cv2.circle(canvas, palm_pt, radius, (0, 0, 0), -1)
                cv2.circle(frame_bgr, palm_pt, radius, (0, 0, 255), 2)
            else:
                prev_point = None
                cv2.circle(frame_bgr, index_pt, 7, (255, 255, 255), 2)
    else:
        prev_point = None
        palette.reset_hover()

    # 상단 팔레트 영역 보호 후 합성
    canvas[: palette.bar_bottom, :] = 0
    gray_canvas = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
    _, mask = cv2.threshold(gray_canvas, 10, 255, cv2.THRESH_BINARY)
    mask_inv = cv2.bitwise_not(mask)

    bg = cv2.bitwise_and(frame_bgr, frame_bgr, mask=mask_inv)
    fg = cv2.bitwise_and(canvas, canvas, mask=mask)
    output = cv2.add(bg, fg)

    palette.draw(output, palette_rects, hover_label, hover_progress)

    cv2.putText(
        output,
        f"{mode} | {palette.active_label}",
        (16, frame_height - 18),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.85,
        (255, 255, 255),
        2,
    )

    cv2.imshow("AirDraw", output)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord("c"):
        clear_canvas()

    if key == ord("["):
        brush_idx = max(0, brush_idx - 1)
    elif key == ord("]"):
        brush_idx = min(len(BRUSH_SIZES) - 1, brush_idx + 1)

    if key == ord("g") and canvas is not None:
        sketch_only = canvas[palette.bar_bottom :, :].copy()
        last_rendered = renderer.render(
            sketch_only,
            out_path="landscape_out.png",
            keep_edges=True,
        )
        saved = renderer.save_capture_pair(sketch_only, last_rendered, out_dir="outputs")
        print("[SAVED]", saved["sketch"], saved["landscape"], saved["compare"])
        cv2.imshow("Landscape", last_rendered)
        cv2.imshow("Compare", cv2.imread(str(saved["compare"])))




camera.release()
hand_landmarker.close()
cv2.destroyAllWindows()
