import cv2
import numpy as np


def main():
    video_path = "d4_test.mp4"
    capture = cv2.VideoCapture(video_path)

    if not capture.isOpened():
        print(f"영상을 열 수 없습니다: {video_path}")
        return

    # 1. 첫 프레임을 배경으로 저장 (사람 없음)
    ret, background = capture.read()
    if not ret or background is None:
        print("첫 프레임을 읽을 수 없습니다.")
        capture.release()
        return

    kernel_open = np.ones((5, 5), np.uint8)
    kernel_close = np.ones((11, 11), np.uint8)
    kernel_dilate = np.ones((5, 5), np.uint8)

    try:
        while True:
            ret, frame = capture.read()
            if not ret or frame is None:
                break

            if background.shape[:2] != frame.shape[:2]:
                bg = cv2.resize(background, (frame.shape[1], frame.shape[0]))
            else:
                bg = background

            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

            # 오탐(10번, 30번 프레임 ~2% 흰색)을 줄이기 위해 색조 폭과 S/V 하한을 상향
            lower_green = np.array([40, 85, 65], dtype=np.uint8)
            upper_green = np.array([82, 255, 255], dtype=np.uint8)
            mask = cv2.inRange(hsv, lower_green, upper_green)

            # 작은 흰 점(얼룩) 제거 후 천 내부 구멍 메우기
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel_open, iterations=2)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel_close, iterations=2)

            # 화면에 띄우는 Mask는 이진 마스크 유지(합성용과 분리)
            mask_clean = mask.copy()

            # 천 가장자리 초록 테두리(spill) 완화용 소프트 마스크
            mask_expanded = cv2.dilate(mask_clean, kernel_dilate, iterations=1)
            mask_soft = cv2.GaussianBlur(mask_expanded, (7, 7), 0)

            alpha = mask_soft.astype(np.float32) / 255.0
            alpha_3ch = np.repeat(alpha[:, :, np.newaxis], 3, axis=2)

            cloak = (
                bg.astype(np.float32) * alpha_3ch
                + frame.astype(np.float32) * (1.0 - alpha_3ch)
            ).astype(np.uint8)

            cv2.imshow("Cloak", cloak)
            cv2.imshow("Mask", mask_clean)

            if (cv2.waitKey(1) & 0xFF) == ord("q"):
                break
    finally:
        capture.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()