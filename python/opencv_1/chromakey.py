from dataclasses import dataclass
import cv2
import numpy as np


@dataclass
class ChromaState:
    enabled: bool = False
    target_hsv: tuple[int, int, int] | None = None
    tol: list[int] | None = None
    view_mode: int = 3  # 0:원본, 1:마스크, 2:제외흑백, 3:제거, 4:합성
    bg_img: np.ndarray | None = None
    sample_box: int = 15
    picking: bool = True

    def __post_init__(self):
        if self.tol is None:
            self.tol = [12, 50, 50]
            
def load_background(bg_path: str | None) -> np.ndarray | None:
    if not bg_path:
        return None
    img = cv2.imread(bg_path)
    if img is None:
        raise FileNotFoundError(f"배경 이미지를 불러올 수 없습니다: {bg_path}")
    return img

def draw_sample_box(frame: np.ndarray, state: ChromaState) -> np.ndarray:
    if not state.picking:
        return frame

    h, w = frame.shape[:2]
    cx, cy = w // 2, h // 2
    half = max(5, state.sample_box // 2)
    cv2.rectangle(
        frame,
        (cx - half, cy - half),
        (cx + half, cy + half),
        (0, 255, 0),
        2,
    )
    return frame

def sample_center_hsv(frame: np.ndarray, box_size: int = 15) -> tuple[int, int, int]:
    h, w = frame.shape[:2]
    half = max(1, box_size // 2)
    cx, cy = w // 2, h // 2
    roi = frame[
        max(0, cy - half) : min(h, cy + half + 1),
        max(0, cx - half) : min(w, cx + half + 1),
    ]
    hsv_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    med = np.median(hsv_roi.reshape(-1, 3), axis=0)
    return tuple(int(v) for v in med)


def build_chroma_mask(
    frame: np.ndarray,
    target_hsv: tuple[int, int, int],
    tol: tuple[int, int, int] = (12, 50, 50),
) -> np.ndarray:
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    th, ts, tv = target_hsv
    dh, ds, dv = tol

    s_low, s_high = max(0, ts - ds), min(255, ts + ds)
    v_low, v_high = max(0, tv - dv), min(255, tv + dv)

    low_h = th - dh
    high_h = th + dh

    if low_h < 0:
        m1 = cv2.inRange(hsv, np.array([0, s_low, v_low]), np.array([high_h, s_high, v_high]))
        m2 = cv2.inRange(
            hsv, np.array([180 + low_h, s_low, v_low]), np.array([179, s_high, v_high])
        )
        mask = cv2.bitwise_or(m1, m2)
    elif high_h > 179:
        m1 = cv2.inRange(hsv, np.array([low_h, s_low, v_low]), np.array([179, s_high, v_high]))
        m2 = cv2.inRange(
            hsv, np.array([0, s_low, v_low]), np.array([high_h - 180, s_high, v_high])
        )
        mask = cv2.bitwise_or(m1, m2)
    else:
        mask = cv2.inRange(
            hsv, np.array([low_h, s_low, v_low]), np.array([high_h, s_high, v_high])
        )

    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)
    return mask


def apply_chroma_key(frame: np.ndarray, state: ChromaState) -> np.ndarray:
    if not state.enabled or state.target_hsv is None:
        return frame

    h, w = frame.shape[:2]
    tol_tuple = tuple(state.tol) if state.tol else (12, 50, 50)
    mask = build_chroma_mask(frame, state.target_hsv, tol_tuple)
    inv_mask = cv2.bitwise_not(mask)

    if state.view_mode == 0:#원본
        return frame
    if state.view_mode == 1:#마스크확인
        return cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    if state.view_mode == 2:#지정색 제외 흑백
        gray_bgr = cv2.cvtColor(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        fg = cv2.bitwise_and(frame, frame, mask=inv_mask)
        bg = cv2.bitwise_and(gray_bgr, gray_bgr, mask=mask)
        return cv2.add(fg, bg)
    if state.view_mode == 3:#지정색 제거
        return cv2.bitwise_and(frame, frame, mask=inv_mask)
    if state.view_mode == 4 and state.bg_img is not None: #배경 합성
        bg_resized = cv2.resize(state.bg_img, (w, h))
        fg = cv2.bitwise_and(frame, frame, mask=inv_mask)
        bg = cv2.bitwise_and(bg_resized, bg_resized, mask=mask)
        return cv2.add(fg, bg)

    return frame


if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("웹캠을 열 수 없습니다.")

    state = ChromaState(enabled=True, view_mode=3, picking=True)

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            raw_frame = frame.copy()
            out = apply_chroma_key(frame, state)
            out = draw_sample_box(out, state)

            info = (
                f"ON:{state.enabled} Pick:{state.picking} Mode:{state.view_mode} "
                f"HSV:{state.target_hsv}"
            )
            cv2.putText(out, info, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
            cv2.imshow("Chroma Test", out)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("k"):
                state.enabled = not state.enabled
            elif key == ord("c"):
                state.target_hsv = sample_center_hsv(raw_frame, state.sample_box)
                state.picking = False
            elif key == ord("p"):
                state.picking = not state.picking
            elif key == ord("r"):
                state.target_hsv = None
                state.picking = True
            elif key == ord("v"):
                state.view_mode = (state.view_mode + 1) % 5
    finally:
        cap.release()
        cv2.destroyAllWindows()