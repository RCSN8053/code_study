from dataclasses import dataclass
import cv2
import numpy as np

TUNER_WIN = "HSV Tuner"
_tuner_ready = False


@dataclass
class ChromaState:
    enabled: bool = False
    target_hsv: tuple[int, int, int] | None = None
    tol: list[int] | None = None
    hsv_min: list[int] | None = None   # [h_min, s_min, v_min]
    hsv_max: list[int] | None = None   # [h_max, s_max, v_max]
    tuner_open: bool = False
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


def sync_hsv_range_from_target(state: ChromaState) -> None:
    if state.target_hsv is None:
        state.hsv_min = None
        state.hsv_max = None
        return
    h, s, v = state.target_hsv
    dh, ds, dv = state.tol if state.tol else [12, 50, 50]
    state.hsv_min = [max(0, h - dh), max(0, s - ds), max(0, v - dv)]
    state.hsv_max = [min(179, h + dh), min(255, s + ds), min(255, v + dv)]


def ensure_tuner_window(state: ChromaState) -> None:
    global _tuner_ready

    if state.tuner_open and _tuner_ready:
        visible = cv2.getWindowProperty(TUNER_WIN, cv2.WND_PROP_VISIBLE)
        if visible < 1:
            state.tuner_open = False

    if not state.tuner_open:
        if _tuner_ready:
            cv2.destroyWindow(TUNER_WIN)
            _tuner_ready = False
        return

    if not _tuner_ready:
        cv2.namedWindow(TUNER_WIN, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(TUNER_WIN, 360, 300)
        h_min, s_min, v_min = state.hsv_min or [0, 50, 50]
        h_max, s_max, v_max = state.hsv_max or [179, 255, 255]

        cv2.createTrackbar("H Min", TUNER_WIN, h_min, 179, lambda _: None)
        cv2.createTrackbar("H Max", TUNER_WIN, h_max, 179, lambda _: None)
        cv2.createTrackbar("S Min", TUNER_WIN, s_min, 255, lambda _: None)
        cv2.createTrackbar("S Max", TUNER_WIN, s_max, 255, lambda _: None)
        cv2.createTrackbar("V Min", TUNER_WIN, v_min, 255, lambda _: None)
        cv2.createTrackbar("V Max", TUNER_WIN, v_max, 255, lambda _: None)
        _tuner_ready = True


def sync_tuner_from_state(state: ChromaState) -> None:
    if not _tuner_ready or state.hsv_min is None or state.hsv_max is None:
        return
    cv2.setTrackbarPos("H Min", TUNER_WIN, int(state.hsv_min[0]))
    cv2.setTrackbarPos("H Max", TUNER_WIN, int(state.hsv_max[0]))
    cv2.setTrackbarPos("S Min", TUNER_WIN, int(state.hsv_min[1]))
    cv2.setTrackbarPos("S Max", TUNER_WIN, int(state.hsv_max[1]))
    cv2.setTrackbarPos("V Min", TUNER_WIN, int(state.hsv_min[2]))
    cv2.setTrackbarPos("V Max", TUNER_WIN, int(state.hsv_max[2]))


def read_tuner_into_state(state: ChromaState) -> None:
    if not state.tuner_open or not _tuner_ready:
        return
    h_min = cv2.getTrackbarPos("H Min", TUNER_WIN)
    h_max = cv2.getTrackbarPos("H Max", TUNER_WIN)
    s_min = cv2.getTrackbarPos("S Min", TUNER_WIN)
    s_max = cv2.getTrackbarPos("S Max", TUNER_WIN)
    v_min = cv2.getTrackbarPos("V Min", TUNER_WIN)
    v_max = cv2.getTrackbarPos("V Max", TUNER_WIN)

    state.hsv_min = [h_min, s_min, v_min]
    state.hsv_max = [h_max, s_max, v_max]


def _clean_mask(mask: np.ndarray) -> np.ndarray:
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)
    return mask


def build_chroma_mask_from_range(
    frame: np.ndarray,
    hsv_min: list[int],
    hsv_max: list[int],
) -> np.ndarray:
    blurred = cv2.GaussianBlur(frame, (5, 5), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

    h_min, s_min, v_min = [int(v) for v in hsv_min]
    h_max, s_max, v_max = [int(v) for v in hsv_max]

    if s_min > s_max:
        s_min, s_max = s_max, s_min
    if v_min > v_max:
        v_min, v_max = v_max, v_min

    # H Min > H Max 인 경우 0/179 경계 wrap-around로 간주
    if h_min > h_max:
        m1 = cv2.inRange(hsv, np.array([h_min, s_min, v_min]), np.array([179, s_max, v_max]))
        m2 = cv2.inRange(hsv, np.array([0, s_min, v_min]), np.array([h_max, s_max, v_max]))
        mask = cv2.bitwise_or(m1, m2)
    else:
        mask = cv2.inRange(hsv, np.array([h_min, s_min, v_min]), np.array([h_max, s_max, v_max]))

    return _clean_mask(mask)


def build_chroma_mask(
    frame: np.ndarray,
    target_hsv: tuple[int, int, int],
    tol: tuple[int, int, int] = (12, 50, 50),
) -> np.ndarray:
    blurred = cv2.GaussianBlur(frame, (5, 5), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)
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

    return _clean_mask(mask)


def apply_chroma_key(frame: np.ndarray, state: ChromaState) -> np.ndarray:
    has_range = state.hsv_min is not None and state.hsv_max is not None
    if not state.enabled or (state.target_hsv is None and not has_range):
        return frame

    h, w = frame.shape[:2]
    if has_range:
        mask = build_chroma_mask_from_range(frame, state.hsv_min, state.hsv_max)
    else:
        tol_tuple = tuple(state.tol) if state.tol else (12, 50, 50)
        mask = build_chroma_mask(frame, state.target_hsv, tol_tuple)

    inv_mask = cv2.bitwise_not(mask)

    if state.view_mode == 0:  # 원본
        return frame
    if state.view_mode == 1:  # 마스크 확인
        return cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    if state.view_mode == 2:  # 지정색 제외 흑백 (대비 보정 포함)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.convertScaleAbs(gray, alpha=1.35, beta=-15)
        gray_bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        return np.where((mask > 0)[..., None], gray_bgr, frame)
    if state.view_mode == 3:  # 지정색 제거
        return cv2.bitwise_and(frame, frame, mask=inv_mask)
    if state.view_mode == 4 and state.bg_img is not None:  # 배경 합성
        bg_resized = cv2.resize(state.bg_img, (w, h))
        return np.where((mask > 0)[..., None], bg_resized, frame)

    return frame