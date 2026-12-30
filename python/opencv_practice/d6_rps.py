import json
import math
import cv2

SHAPE_COLORS = {
    "ROCK": (0, 0, 255),       # 빨강
    "SCISSORS": (0, 255, 0),   # 초록
    "PAPER": (255, 0, 0),      # 파랑
    "OTHER": (0, 255, 255),    # 노랑
}

RESULT_COLORS = {
    "WIN": (0, 255, 0),        # 초록 (이김)
    "LOSE": (0, 0, 255),       # 빨강 (짐)
    "DRAW": (255, 0, 0),       # 파랑 (비김)
    "INVALID": (0, 255, 255),  # 노랑 (무효)
}

BEATS = {
    "ROCK": "SCISSORS",
    "SCISSORS": "PAPER",
    "PAPER": "ROCK",
}


def dist(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def classify_hand(landmarks):
    wrist = landmarks[0]

    thumb_extended = dist(wrist, landmarks[4]) > dist(wrist, landmarks[2]) * 1.15

    finger_pairs = [
        (8, 6),    # 검지
        (12, 10),  # 중지
        (16, 14),  # 약지
        (20, 18),  # 소지
    ]
    four_fingers = [
        dist(wrist, landmarks[tip_idx]) > dist(wrist, landmarks[pip_idx]) * 1.15
        for tip_idx, pip_idx in finger_pairs
    ]
    thumb, index, middle, ring, pinky = (thumb_extended, *four_fingers)

    # 네 손가락이 모두 접히면 바위(회전·좌우 반전·엄지 위치 편차 대응)
    if not any(four_fingers):
        return "ROCK"
    if index and middle and not ring and not pinky:
        return "SCISSORS"
    if thumb and all(four_fingers):
        return "PAPER"
    return "OTHER"


def judge_round(player_shape, computer_shape):
    if player_shape == computer_shape:
        return "DRAW"
    if BEATS[player_shape] == computer_shape:
        return "WIN"
    return "LOSE"


def main():
    with open("d6_hand.json", encoding="utf-8") as hand_file:
        hands_by_frame = json.load(hand_file)
    with open("d6_computer.json", encoding="utf-8") as computer_file:
        computer_shapes = json.load(computer_file)

    cap = cv2.VideoCapture("d6_hand.mp4")

    round_idx = 0
    wins = 0
    losses = 0
    last_result = None  # 첫 판 전에는 None -> 결과 상자 미표시

    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # 거울 화면으로 좌우 반전
        mirrored = cv2.flip(frame, 1)

        # 현재 프레임의 손 모양 판정 (관절 좌표는 뒤집기 전 기준)
        current_shape = None
        if frame_idx < len(hands_by_frame) and hands_by_frame[frame_idx]:
            landmarks = hands_by_frame[frame_idx][0]
            current_shape = classify_hand(landmarks)

        # 모양 상자 (손이 있을 때만)
        if current_shape is not None:
            cv2.rectangle(
                mirrored,
                (20, 20),
                (120, 80),
                SHAPE_COLORS[current_shape],
                -1,
            )

        # 결과 상자 (한 판 이상 진행한 뒤부터 유지)
        if last_result is not None:
            cv2.rectangle(
                mirrored,
                (520, 20),
                (620, 80),
                RESULT_COLORS[last_result],
                -1,
            )

        # 이긴 판 네모 (초록)
        for n in range(wins):
            cv2.rectangle(
                mirrored,
                (20 + 40 * n, 400),
                (50 + 40 * n, 430),
                (0, 255, 0),
                -1,
            )

        # 진 판 네모 (빨강)
        for n in range(losses):
            cv2.rectangle(
                mirrored,
                (20 + 40 * n, 440),
                (50 + 40 * n, 470),
                (0, 0, 255),
                -1,
            )

        cv2.imshow("Game", mirrored)

        # 천천히 보며 스페이스를 누르려면 100으로 두고 확인
        key = cv2.waitKey(100) & 0xFF
        if key == ord("q"):
            break
        if key == ord(" ") and round_idx < len(computer_shapes):
            computer_shape = computer_shapes[round_idx]
            if current_shape is None or current_shape == "OTHER":
                last_result = "INVALID"
            else:
                last_result = judge_round(current_shape, computer_shape)
                if last_result == "WIN":
                    wins += 1
                elif last_result == "LOSE":
                    losses += 1
            round_idx += 1

        frame_idx += 1

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
