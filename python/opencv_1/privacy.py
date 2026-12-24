import cv2
from dataclasses import dataclass, field

MODE_CONTROLS = {
    "Mosaic": {"step": 4, "min": 4, "max": 64},
    "Blur": {"step": 6, "min": 3, "max": 101},
    "Stick": {"step": 0.04, "min": 0.06, "max": 0.6},
}

STICK_CONFIG = {
    "frontal": {"center_ratio": 0.30, "width_scale": 1.0, "height_scale": 1.0},
    "profile": {"center_ratio": 0.34, "width_scale": 0.85, "height_scale": 0.65},
}

SMOOTH_ALPHA = 0.35
MAX_HOLD_FRAMES = 6

@dataclass
class PrivacyState:
    enabled: bool = False
    mode_idx: int = 0
    modes: tuple = ("Mosaic", "Blur", "Stick")
    levels: dict = field(
        default_factory=lambda: {"Mosaic": 12, "Blur": 25, "Stick": 0.32}
    )
    tracks: list = field(default_factory=list)

    @property
    def mode_name(self) -> str:
        return self.modes[self.mode_idx]


def load_cascades():
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    profile_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_profileface.xml"
    )
    if face_cascade.empty() or profile_cascade.empty():
        raise RuntimeError("Cascade XML 파일을 불러올 수 없습니다.")
    return face_cascade, profile_cascade


def _overlap_ratio(a, b) -> float:
    ax1, ay1, aw, ah = a
    bx1, by1, bw, bh = b
    ix1 = max(ax1, bx1)
    iy1 = max(ay1, by1)
    ix2 = min(ax1 + aw, bx1 + bw)
    iy2 = min(ay1 + ah, by1 + bh)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    union = aw * ah + bw * bh - inter
    return inter / union if union > 0 else 0.0


def detect_faces_with_profile(gray, face_cascade, profile_cascade):
    frame_w = gray.shape[1]
    candidates = []

    frontal = face_cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=4, minSize=(60, 60)
    )
    for (x, y, w, h) in frontal:
        candidates.append((0, int(x), int(y), int(w), int(h), "frontal"))

    left_profile = profile_cascade.detectMultiScale(
        gray, scaleFactor=1.15, minNeighbors=4, minSize=(60, 60)
    )
    for (x, y, w, h) in left_profile:
        candidates.append((1, int(x), int(y), int(w), int(h), "profile"))

    flipped = cv2.flip(gray, 1)
    right_profile = profile_cascade.detectMultiScale(
        flipped, scaleFactor=1.15, minNeighbors=4, minSize=(60, 60)
    )
    for (x, y, w, h) in right_profile:
        orig_x = frame_w - (x + w)
        candidates.append((1, int(orig_x), int(y), int(w), int(h), "profile"))

    candidates.sort(key=lambda item: (item[0], -(item[3] * item[4])))

    merged = []
    for _, x, y, w, h, kind in candidates:
        box = (x, y, w, h)
        if all(_overlap_ratio(box, kept[:4]) < 0.35 for kept in merged):
            merged.append((x, y, w, h, kind))

    return merged


def apply_mosaic(roi, block_size: int):
    h, w = roi.shape[:2]
    if h == 0 or w == 0:
        return roi
    block_size = max(1, int(block_size))
    gw = max(1, w // block_size)
    gh = max(1, h // block_size)
    small = cv2.resize(roi, (gw, gh), interpolation=cv2.INTER_LINEAR)
    roi[:] = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
    return roi


def apply_blur(roi, ksize: int):
    if roi.size == 0:
        return roi
    ksize = max(1, int(ksize))
    if ksize % 2 == 0:
        ksize += 1
    roi[:] = cv2.GaussianBlur(roi, (ksize, ksize), 0)
    return roi


def apply_stick(roi, height_ratio: float, kind: str = "frontal"):
    h, w = roi.shape[:2]
    if h == 0 or w == 0:
        return roi

    cfg = STICK_CONFIG.get(kind, STICK_CONFIG["frontal"])
    band_h = max(4, int(h * height_ratio * cfg["height_scale"]))
    center_y = int(h * cfg["center_ratio"])
    y1 = max(0, center_y - band_h // 2)
    y2 = min(h, y1 + band_h)

    band_w = max(8, int(w * cfg["width_scale"]))
    if kind == "frontal":
        x1, x2 = 0, w
    else:
        x1 = max(0, (w - band_w) // 2)
        x2 = min(w, x1 + band_w)

    cv2.rectangle(roi, (x1, y1), (x2, y2), (0, 0, 0), -1)
    return roi


def adjust_level(mode_name: str, direction: int, levels: dict):
    cfg = MODE_CONTROLS[mode_name]
    current = levels[mode_name]
    updated = current + direction * cfg["step"]
    updated = max(cfg["min"], min(cfg["max"], updated))

    if mode_name == "Blur":
        k = int(round(updated))
        if k % 2 == 0:
            k = k + 1 if direction > 0 else k - 1
        updated = max(cfg["min"], min(cfg["max"], k))
    elif mode_name == "Mosaic":
        updated = int(round(updated))
    else:
        updated = round(updated, 2)

    levels[mode_name] = updated
    return updated


def _box_center_dist(a, b) -> float:
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    acx, acy = ax + aw * 0.5, ay + ah * 0.5
    bcx, bcy = bx + bw * 0.5, by + bh * 0.5
    return ((acx - bcx) ** 2 + (acy - bcy) ** 2) ** 0.5


def smooth_faces(detections, tracks, alpha=SMOOTH_ALPHA, max_missed=MAX_HOLD_FRAMES):
    matched_track_indices = set()
    output_boxes = []

    for det in detections:
        x, y, w, h, kind = det
        diag = max(1.0, (w * w + h * h) ** 0.5)
        best_idx = None
        best_dist = diag * 0.75

        for idx, tr in enumerate(tracks):
            if idx in matched_track_indices:
                continue
            d = _box_center_dist(det[:4], tr["box"])
            if d < best_dist:
                best_dist = d
                best_idx = idx

        if best_idx is not None:
            tr = tracks[best_idx]
            prev = tr["box"]
            tr["box"] = [
                alpha * x + (1.0 - alpha) * prev[0],
                alpha * y + (1.0 - alpha) * prev[1],
                alpha * w + (1.0 - alpha) * prev[2],
                alpha * h + (1.0 - alpha) * prev[3],
            ]
            tr["kind"] = kind
            tr["missed"] = 0
            matched_track_indices.add(best_idx)
        else:
            tracks.append(
                {
                    "box": [float(x), float(y), float(w), float(h)],
                    "kind": kind,
                    "missed": 0,
                }
            )
            matched_track_indices.add(len(tracks) - 1)

    next_tracks = []
    for idx, tr in enumerate(tracks):
        if idx not in matched_track_indices:
            tr["missed"] += 1
        if tr["missed"] <= max_missed:
            next_tracks.append(tr)
            bx, by, bw, bh = tr["box"]
            output_boxes.append(
                (int(round(bx)), int(round(by)), int(round(bw)), int(round(bh)), tr["kind"])
            )
    tracks[:] = next_tracks
    return output_boxes

def apply_privacy(frame, state: PrivacyState, face_cascade, profile_cascade):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    raw_faces = detect_faces_with_profile(gray, face_cascade, profile_cascade)
    faces = smooth_faces(raw_faces, state.tracks)

    if not state.enabled:
        return frame

    frame_h, frame_w = frame.shape[:2]
    mode_name = state.mode_name

    for (x, y, w, h, kind) in faces:
        x1 = max(0, x)
        y1 = max(0, y)
        x2 = min(frame_w, x + w)
        y2 = min(frame_h, y + h)
        if x2 <= x1 or y2 <= y1:
            continue

        roi = frame[y1:y2, x1:x2]
        if mode_name == "Mosaic":
            apply_mosaic(roi, state.levels["Mosaic"])
        elif mode_name == "Blur":
            apply_blur(roi, state.levels["Blur"])
        elif mode_name == "Stick":
            apply_stick(roi, state.levels["Stick"], kind=kind)

    return frame

if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("웹캠을 열 수 없습니다.")

    face_cascade, profile_cascade = load_cascades()
    state = PrivacyState(enabled=True)

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            frame = apply_privacy(frame, state, face_cascade, profile_cascade)
            cv2.putText(
                frame,
                f"{state.mode_name} ({'ON' if state.enabled else 'OFF'}) | Lv: {lv}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2,
            )
            cv2.imshow("Privacy Test", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("m"):
                state.enabled = not state.enabled
            elif key == ord("n"):
                state.mode_idx = (state.mode_idx + 1) % len(state.modes)
            elif key in (ord("+"), ord("="), ord("u")):
                adjust_level(state.mode_name, +1, state.levels)
            elif key in (ord("-"), ord("_"), ord("d")):
                adjust_level(state.mode_name, -1, state.levels)
    finally:
        cap.release()
        cv2.destroyAllWindows()