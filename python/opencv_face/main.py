import cv2

from chromakey import (
    ChromaState,
    apply_chroma_key,
    draw_sample_box,
    ensure_tuner_window,
    load_background,
    read_tuner_into_state,
    sample_center_hsv,
    sync_hsv_range_from_target,
    sync_tuner_from_state,
)
from privacy import (
    PrivacyState,
    adjust_level,
    apply_privacy,
    load_cascades,
)

BG_PATH = None  # 예: "bg.jpg"


def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("웹캠을 열 수 없습니다.")

    face_cascade, profile_cascade = load_cascades()
    privacy_state = PrivacyState(enabled=True)
    chroma_state = ChromaState(
        enabled=True,
        view_mode=3,
        picking=True,
        bg_img=load_background(BG_PATH),
    )

    win_name = "Vision Pipeline"

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            # 1) HSV 튜너 창 동기화 및 슬라이더 값 읽기
            ensure_tuner_window(chroma_state)
            read_tuner_into_state(chroma_state)

            # 2) 샘플링용 원본 프레임 확보
            raw_frame = frame.copy()

            # 3) 얼굴 프라이버시 -> 크로마키 -> 샘플링 박스
            frame = apply_privacy(frame, privacy_state, face_cascade, profile_cascade)
            frame = apply_chroma_key(frame, chroma_state)
            frame = draw_sample_box(frame, chroma_state)

            p_lv = privacy_state.levels[privacy_state.mode_name]
            hud = (
                f"P:{'ON' if privacy_state.enabled else 'OFF'}({privacy_state.mode_name}:{p_lv}) "
                f"| C:{'ON' if chroma_state.enabled else 'OFF'}(v{chroma_state.view_mode}, "
                f"Tuner:{'ON' if chroma_state.tuner_open else 'OFF'})"
            )
            cv2.putText(frame, hud, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2)
            cv2.imshow(win_name, frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break

            # Privacy controls
            elif key == ord("m"):
                privacy_state.enabled = not privacy_state.enabled
            elif key == ord("n"):
                privacy_state.mode_idx = (privacy_state.mode_idx + 1) % len(privacy_state.modes)
            elif key in (ord("+"), ord("="), ord("u")):
                adjust_level(privacy_state.mode_name, +1, privacy_state.levels)
            elif key in (ord("-"), ord("_"), ord("d")):
                adjust_level(privacy_state.mode_name, -1, privacy_state.levels)

            # Chroma key controls
            elif key == ord("k"):
                chroma_state.enabled = not chroma_state.enabled
            elif key == ord("c"):
                chroma_state.target_hsv = sample_center_hsv(raw_frame, chroma_state.sample_box)
                chroma_state.picking = False
                sync_hsv_range_from_target(chroma_state)
                sync_tuner_from_state(chroma_state)
            elif key == ord("p"):
                chroma_state.picking = not chroma_state.picking
            elif key == ord("r"):
                chroma_state.target_hsv = None
                chroma_state.hsv_min = None
                chroma_state.hsv_max = None
                chroma_state.picking = True
            elif key == ord("v"):
                chroma_state.view_mode = (chroma_state.view_mode + 1) % 5
            elif key == ord("t"):
                chroma_state.tuner_open = not chroma_state.tuner_open
                ensure_tuner_window(chroma_state)
                sync_tuner_from_state(chroma_state)
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()