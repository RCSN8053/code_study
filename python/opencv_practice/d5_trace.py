import json
import cv2
import numpy as np

VIDEO_PATH = "d5_hand.mp4"
JSON_PATH = "d5_hand.json"
WINDOW_NAME = "Draw"

RED = (0, 0, 255)
GREEN = (0, 255, 0)

with open(JSON_PATH, "r", encoding="utf-8") as hand_file:
    hands_by_frame = json.load(hand_file)

cap = cv2.VideoCapture(VIDEO_PATH)
if not cap.isOpened():
    raise RuntimeError(f"영상을 열 수 없습니다: {VIDEO_PATH}")

canvas = None
prev_pt = None
frame_idx = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # 1. 좌우 반전으로 거울 화면 생성
    frame = cv2.flip(frame, 1)
    height, width = frame.shape[:2]

    if canvas is None:
        canvas = np.zeros_like(frame)

    hands = hands_by_frame[frame_idx] if frame_idx < len(hands_by_frame) else []

    if hands:
        hand = hands[0]  # 관절 21개 목록, 각 원소는 [x, y]

        # 거울 화면 기준 검지 끝(8번) 픽셀 좌표
        idx_tip = hand[8]
        x_px = int((1.0 - idx_tip[0]) * width)
        y_px = int(idx_tip[1] * height)
        x_px = max(0, min(width - 1, x_px))
        y_px = max(0, min(height - 1, y_px))
        curr_pt = (x_px, y_px)

        # 2. 손이 있는 프레임에만 초록 원 표시 (캔버스에는 남기지 않음)
        cv2.circle(frame, curr_pt, 8, GREEN, -1)

        # 검지/중지 펴짐 판정 (화면 위쪽일수록 y가 작음)
        index_extended = hand[8][1] < hand[6][1]
        middle_extended = hand[12][1] < hand[10][1]

        # 3. 검지만 편 프레임이 이어질 때만 빨간 선 누적
        if index_extended and not middle_extended:
            if prev_pt is not None:
                cv2.line(canvas, prev_pt, curr_pt, RED, 4)
            prev_pt = curr_pt
        else:
            # 검지+중지 동시 폄 구간: 선을 긋지 않고 다음 구간은 새 선으로 시작
            prev_pt = None
    else:
        # 손이 없는 프레임: 이전 좌표 초기화
        prev_pt = None

    # 캔버스의 선과 현재 프레임 합성 (선과 원 외 다른 요소 미표시)
    display = frame.copy()
    line_mask = np.any(canvas != 0, axis=2)
    display[line_mask] = canvas[line_mask]

    cv2.imshow(WINDOW_NAME, display)

    # 실제 속도 확인 시 waitKey(33), 빠르게 넘기려면 waitKey(1)
    key = cv2.waitKey(33) & 0xFF
    if key == ord("q"):
        break
    if key == ord("c"):
        canvas = np.zeros_like(frame)
        prev_pt = None

    frame_idx += 1

cap.release()

# 마지막 화면 확인용 (바로 닫으려면 아래 두 줄 제거)
cv2.waitKey(0)
cv2.destroyAllWindows()
