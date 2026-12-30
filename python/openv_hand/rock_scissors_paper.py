import math
import random
import time
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

CHOICES = ["ROCK", "SCISSORS", "PAPER"]

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17),
]
FINGER_TIPS = {4, 8, 12, 16, 20}

STYLES = {
    "P1": {"line": (255, 210, 70), "tip": (0, 200, 255), "badge": (255, 210, 70)},
    "P2": {"line": (210, 110, 255), "tip": (255, 90, 180), "badge": (210, 110, 255)},
    "CPU": {"line": (120, 235, 160), "tip": (70, 210, 120), "badge": (120, 235, 160)},
}


def dist(p1, p2) -> float:
    return math.hypot(p1.x - p2.x, p1.y - p2.y)


def draw_hand_marks(frame, hand_landmarks, key: str):
    h, w, _ = frame.shape
    style = STYLES[key]
    points = [(int(lm.x * w), int(lm.y * h)) for lm in hand_landmarks]

    for start_idx, end_idx in HAND_CONNECTIONS:
        cv2.line(frame, points[start_idx], points[end_idx], style["line"], 2)

    for idx, (x, y) in enumerate(points):
        if idx in FINGER_TIPS:
            cv2.circle(frame, (x, y), 6, style["tip"], -1)
            cv2.circle(frame, (x, y), 6, (255, 255, 255), 1)
        else:
            cv2.circle(frame, (x, y), 3, (240, 240, 240), -1)

    wx, wy = points[0]
    cv2.putText(
        frame,
        key,
        (max(10, wx - 18), min(h - 10, wy + 24)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        style["badge"],
        2,
    )


def get_finger_states(hand_landmarks) -> list[int]:
    thumb = (
        1
        if dist(hand_landmarks[4], hand_landmarks[17])
        > dist(hand_landmarks[3], hand_landmarks[17]) * 1.05
        else 0
    )
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    others = [
        1
        if dist(hand_landmarks[tip], hand_landmarks[0])
        > dist(hand_landmarks[pip], hand_landmarks[0])
        else 0
        for tip, pip in zip(tips, pips)
    ]
    return [thumb] + others


def classify_rps(finger_states: list[int]) -> str:
    count = sum(finger_states)
    if count <= 1:
        return "ROCK"
    if count == 2:
        return "SCISSORS"
    if count >= 4:
        return "PAPER"
    return "UNKNOWN"


def judge_match(left_label: str, right_label: str, left_move: str, right_move: str) -> str:
    if left_move == right_move:
        return "DRAW"
    wins = {("ROCK", "SCISSORS"), ("SCISSORS", "PAPER"), ("PAPER", "ROCK")}
    return f"{left_label} WIN" if (left_move, right_move) in wins else f"{right_label} WIN"


def draw_panel(frame, x1, y1, x2, y2, alpha=0.6):
    overlay = frame.copy()
    cv2.rectangle(overlay, (x1, y1), (x2, y2), (18, 20, 26), -1)
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)


def draw_player_card(
    frame,
    label: str,
    move: str,
    states: list[int] | None,
    score: int,
    align: str,
    is_cpu: bool = False,
):
    h, w, _ = frame.shape
    card_w, card_h = 260, 112
    y1, y2 = h - card_h - 16, h - 16
    x1 = 16 if align == "left" else w - card_w - 16
    x2 = x1 + card_w

    draw_panel(frame, x1, y1, x2, y2)
    accent = STYLES[label]["badge"]
    cv2.rectangle(frame, (x1, y1), (x1 + 6, y2), accent, -1)

    cv2.putText(
        frame,
        f"{label}  |  SCORE {score}",
        (x1 + 16, y1 + 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        accent,
        2,
    )
    cv2.putText(
        frame,
        move,
        (x1 + 16, y1 + 66),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.85,
        (255, 255, 255),
        2,
    )

    if is_cpu:
        sub = "AUTO CPU (1 HAND)"
    elif states is not None:
        sub = "T I M R P : " + " ".join(str(v) for v in states)
    else:
        sub = "NO HAND"

    cv2.putText(
        frame,
        sub,
        (x1 + 16, y1 + 98),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (190, 200, 215),
        1,
    )


def main(model_path: str = "hand_landmarker.task"):
    base_options = python.BaseOptions(model_asset_path=model_path)
    options = vision.HandLandmarkerOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.VIDEO,
        num_hands=2,
    )

    cap = cv2.VideoCapture(0)
    scores = {"P1": 0, "P2": 0, "CPU": 0}
    round_state = "IDLE"  # IDLE -> COUNTDOWN -> RESULT
    start_ts = 0.0
    banner_text = "SPACE: Start (1P/2P Auto) | Q: Quit"
    active_mode = "1P"  # "1P" or "2P"
    locked_moves = {"left": None, "right": None}

    with vision.HandLandmarker.create_from_options(options) as landmarker:
        while cap.isOpened():
            ok, frame = cap.read()
            if not ok:
                break

            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            timestamp_ms = int(time.time() * 1000)
            detection = landmarker.detect_for_video(mp_image, timestamp_ms)

            hands = (
                sorted(detection.hand_landmarks, key=lambda lm: lm[0].x)
                if detection.hand_landmarks
                else []
            )
            hand_count = len(hands)

            # 현재 화면 기준 모드 결정 (결과 표시 중엔 확정된 모드 유지)
            preview_mode = "2P" if hand_count >= 2 else "1P"
            shown_mode = active_mode if round_state == "RESULT" else preview_mode

            live_moves = {"left": "NONE", "right": "NONE"}
            live_states = {"left": None, "right": None}

            if hand_count >= 2:
                for slot, hand in zip(["left", "right"], hands[:2]):
                    tag = "P1" if slot == "left" else "P2"
                    draw_hand_marks(frame, hand, tag)
                    states = get_finger_states(hand)
                    live_states[slot] = states
                    live_moves[slot] = classify_rps(states)
            elif hand_count == 1:
                hand = hands[0]
                draw_hand_marks(frame, hand, "P1")
                states = get_finger_states(hand)
                live_states["left"] = states
                live_moves["left"] = classify_rps(states)

            now = time.time()
            if round_state == "COUNTDOWN":
                remain = max(1, 3 - int(now - start_ts))
                mode_tag = "2P (P1 vs P2)" if hand_count >= 2 else "1P (P1 vs CPU)"
                banner_text = f"{mode_tag}  READY... {remain}"

                if now - start_ts >= 3.0:
                    if hand_count >= 2:
                        active_mode = "2P"
                        p1, p2 = live_moves["left"], live_moves["right"]
                        if p1 in ("NONE", "UNKNOWN") or p2 in ("NONE", "UNKNOWN"):
                            locked_moves = {"left": None, "right": None}
                            banner_text = "2P UNCLEAR - TRY AGAIN"
                        else:
                            locked_moves = {"left": p1, "right": p2}
                            outcome = judge_match("P1", "P2", p1, p2)
                            if outcome == "P1 WIN":
                                scores["P1"] += 1
                            elif outcome == "P2 WIN":
                                scores["P2"] += 1
                            banner_text = f"[2P] {outcome} ({p1} vs {p2})"
                    elif hand_count == 1:
                        active_mode = "1P"
                        p1 = live_moves["left"]
                        if p1 in ("NONE", "UNKNOWN"):
                            locked_moves = {"left": None, "right": None}
                            banner_text = "1P UNCLEAR - TRY AGAIN"
                        else:
                            cpu = random.choice(CHOICES)
                            locked_moves = {"left": p1, "right": cpu}
                            outcome = judge_match("P1", "CPU", p1, cpu)
                            if outcome == "P1 WIN":
                                scores["P1"] += 1
                            elif outcome == "CPU WIN":
                                scores["CPU"] += 1
                            banner_text = f"[1P] {outcome} ({p1} vs {cpu})"
                    else:
                        locked_moves = {"left": None, "right": None}
                        banner_text = "NO HAND DETECTED"

                    round_state = "RESULT"
                    start_ts = now

            elif round_state == "RESULT":
                if now - start_ts >= 2.5:
                    round_state = "IDLE"
                    locked_moves = {"left": None, "right": None}
                    banner_text = "SPACE: Next (1P/2P Auto) | Q: Quit"

            # 상단 단일 배너
            draw_panel(frame, 16, 14, w - 16, 64, alpha=0.65)
            cv2.putText(
                frame,
                banner_text,
                (32, 48),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.85,
                (245, 250, 255),
                2,
            )

            # 하단 좌/우 카드 (손 1개면 오른쪽은 CPU, 손 2개면 P2)
            right_label = "P2" if shown_mode == "2P" else "CPU"
            right_is_cpu = right_label == "CPU"

            left_disp = (
                locked_moves["left"]
                if (round_state == "RESULT" and locked_moves["left"])
                else live_moves["left"]
            )
            if round_state == "RESULT" and locked_moves["right"]:
                right_disp = locked_moves["right"]
            elif right_is_cpu:
                right_disp = "READY" if round_state == "COUNTDOWN" else "CPU"
            else:
                right_disp = live_moves["right"]

            draw_player_card(
                frame,
                "P1",
                left_disp,
                live_states["left"],
                scores["P1"],
                "left",
                is_cpu=False,
            )
            draw_player_card(
                frame,
                right_label,
                right_disp,
                live_states["right"],
                scores[right_label],
                "right",
                is_cpu=right_is_cpu,
            )

            cv2.imshow("RPS Auto 1P/2P", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord(" ") and round_state == "IDLE":
                round_state = "COUNTDOWN"
                start_ts = time.time()
                locked_moves = {"left": None, "right": None}

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
