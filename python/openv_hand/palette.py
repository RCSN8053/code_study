import time
import cv2

# (라벨, 텍스처키, BGR색상)
COLOR_PALETTE = [
    ("SKY", "sky", (240, 190, 90)),
    ("CLOUD", "cloud", (245, 245, 245)),
    ("MOUNTAIN", "mountain", (130, 110, 100)),
    ("FOREST", "forest", (35, 115, 35)),
    ("GRASS", "grass", (60, 200, 90)),
    ("WATER", "water", (220, 110, 25)),
    ("SAND", "sand", (140, 210, 235)),
]

ACTION_PALETTE = [
    ("CLEAR", "clear", (55, 55, 55)),
]


class PaletteManager:
    def __init__(self, dwell_sec: float = 0.28, clear_dwell_sec: float = 0.6, clear_cooldown_sec: float = 1.5):
        self.dwell_sec = dwell_sec
        self.clear_dwell_sec = clear_dwell_sec
        self.clear_cooldown_sec = clear_cooldown_sec

        self.active_label = "WATER"
        self.active_terrain = "water"
        self.active_color = (220, 110, 25)

        self._hover_label = None
        self._hover_start = 0.0
        self._last_clear_time = 0.0
        self.bar_bottom = 0

    def build_rects(self, frame_width: int, frame_height: int):
        margin = 10
        gap = 8
        row_h = max(44, int(frame_height * 0.085))

        rects = []

        # 1행(맨 위): 액션 버튼 (CLEAR 등) — 내려올 때 스치지 않도록 상단에 배치
        y1 = margin
        y2 = y1 + max(34, int(row_h * 0.72))
        n_actions = len(ACTION_PALETTE)
        a_width = max(80, (frame_width - margin * 2 - gap * (n_actions - 1)) // n_actions)
        for i, (label, terrain, color) in enumerate(ACTION_PALETTE):
            x1 = margin + i * (a_width + gap)
            x2 = frame_width - margin if i == n_actions - 1 else x1 + a_width
            rects.append({
                "kind": "action",
                "label": label,
                "terrain": terrain,
                "color": color,
                "rect": (x1, y1, x2, y2),
            })

        # 2행(아래): 자연 색 8개
        y3 = y2 + gap
        y4 = y3 + row_h
        n_colors = len(COLOR_PALETTE)
        c_width = max(40, (frame_width - margin * 2 - gap * (n_colors - 1)) // n_colors)
        for i, (label, terrain, color) in enumerate(COLOR_PALETTE):
            x1 = margin + i * (c_width + gap)
            x2 = frame_width - margin if i == n_colors - 1 else x1 + c_width
            rects.append({
                "kind": "color",
                "label": label,
                "terrain": terrain,
                "color": color,
                "rect": (x1, y3, x2, y4),
            })

        self.bar_bottom = y4 + margin
        return rects


    def update_selection(self, point, rects, on_clear):
        """팔레트 위 체류 시간을 계산해 색 변경 또는 CLEAR를 실행한다."""
        now = time.monotonic()
        item = self.hit_test(point, rects)
        if item is None:
            self._hover_label = None
            return None, 0.0

        label = item["label"]
        if label != self._hover_label:
            self._hover_label = label
            self._hover_start = now

        elapsed = max(0.0, now - self._hover_start)
        required_dwell = self.clear_dwell_sec if label == "CLEAR" else self.dwell_sec
        progress = min(1.0, elapsed / required_dwell) if required_dwell > 0 else 1.0

        if elapsed >= required_dwell:
            if item["kind"] == "color":
                self.active_label = item["label"]
                self.active_terrain = item["terrain"]
                self.active_color = item["color"]
            elif label == "CLEAR":
                if now - self._last_clear_time > self.clear_cooldown_sec:
                    on_clear()
                    self._last_clear_time = now
                    self._hover_label = None
                    progress = 0.0

        return label, progress


    def reset_hover(self):
        self._hover_label = None

    def draw(self, frame, rects, hover_label=None, hover_progress=0.0):
        for item in rects:
            x1, y1, x2, y2 = item["rect"]
            color = item["color"]
            label = item["label"]

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, -1)

            # 현재 선택된 색 테두리
            if item["kind"] == "color" and label == self.active_label:
                cv2.rectangle(frame, (x1 - 2, y1 - 2), (x2 + 2, y2 + 2), (255, 255, 255), 3)

            # 체류 선택 진행 바(하단 게이지)
            if label == hover_label and hover_progress > 0:
                prog_x = x1 + int((x2 - x1) * hover_progress)
                cv2.rectangle(frame, (x1, y2 - 6), (prog_x, y2), (0, 255, 255), -1)

            # 밝은 색(CLOUD, SAND)은 어두운 글씨로 가독성 확보
            is_bright = sum(color) > 580
            txt_color = (20, 20, 20) if is_bright else (255, 255, 255)
            font_scale = 0.45 if item["kind"] == "color" else 0.65
            text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 2)[0]
            tx = x1 + (x2 - x1 - text_size[0]) // 2
            ty = y1 + (y2 - y1 + text_size[1]) // 2
            cv2.putText(frame, label, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, font_scale, txt_color, 2)

    def hit_test(self, point, rects):
        px, py = point
        for item in rects:
            x1, y1, x2, y2 = item["rect"]
            if x1 <= px <= x2 and y1 <= py <= y2:
                return item
        return None
