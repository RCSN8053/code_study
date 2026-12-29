from pathlib import Path
import cv2
import numpy as np

from datetime import datetime

# 덩어리(connectedComponents)마다 다른 사진을 섞을 지형
PER_BLOB_TERRAINS = {"cloud"}

# 화면 비율에 맞춰 늘려 쓰는 지형
RESIZE_TERRAINS = {"sky"}

# 파일이 없어도 노이즈 폴백을 우선 쓰기 편한 지형(파일이 있으면 그걸 사용)
NOISE_PREFERRED_TERRAINS = {"sky"}

IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")


def _tile_to_size(tile: np.ndarray, width: int, height: int) -> np.ndarray:
    th, tw = tile.shape[:2]
    nx = (width + tw - 1) // tw
    ny = (height + th - 1) // th
    tiled = np.tile(tile, (ny, nx, 1))
    return tiled[:height, :width]


def _make_fallback_texture(bgr: tuple[int, int, int], terrain: str, size: int = 512) -> np.ndarray:
    """텍스처가 없을 때 쓰는 테스트용 노이즈 이미지"""
    seed = sum((i + 1) * ord(ch) for i, ch in enumerate(terrain))
    rng = np.random.default_rng(seed)
    noise = rng.integers(-20, 20, (size, size, 1), dtype=np.int16)
    base = np.array(bgr, dtype=np.int16)
    img = np.clip(base + noise, 0, 255).astype(np.uint8)
    return cv2.GaussianBlur(img, (11, 11), 0)


def _match_brightness(patch: np.ndarray, target_roi: np.ndarray, strength: float = 0.35) -> np.ndarray:
    """덩어리 주변 밝기와 텍스처 평균 밝기 차이를 살짝 줄여 이질감을 완화"""
    patch_gray = float(cv2.cvtColor(patch.astype(np.uint8), cv2.COLOR_BGR2GRAY).mean())
    target_gray = float(cv2.cvtColor(target_roi.astype(np.uint8), cv2.COLOR_BGR2GRAY).mean())
    if patch_gray < 1.0:
        return patch
    ratio = np.clip(target_gray / patch_gray, 0.72, 1.35)
    scale = 1.0 + (ratio - 1.0) * strength
    return np.clip(patch * scale, 0.0, 255.0)


class LandscapeRenderer:
    def __init__(
        self,
        textures_dir: str | Path,
        color_palette,
        auto_create_dummies: bool = False,
        blob_min_area: int = 350,
    ):
        self.textures_dir = Path(textures_dir)
        self.color_palette = color_palette
        self.blob_min_area = blob_min_area
        self.textures: dict[str, np.ndarray] = {}
        self.texture_pools: dict[str, list[np.ndarray]] = {}

        if auto_create_dummies:
            self.ensure_dummy_textures()
        self._load_textures()

    def _find_single_file(self, terrain: str) -> Path | None:
        for ext in IMAGE_EXTS:
            candidate = self.textures_dir / f"{terrain}{ext}"
            if candidate.exists():
                return candidate
        return None

    def _find_pool_files(self, terrain: str) -> list[Path]:
        subdir = self.textures_dir / terrain
        if not subdir.is_dir():
            return []
        files = [
            p for p in sorted(subdir.iterdir())
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS
        ]
        return files

    def ensure_dummy_textures(self):
        """누락된 단일 텍스처만 테스트용 PNG로 생성(cloud 폴더가 있으면 건너뜀)"""
        self.textures_dir.mkdir(parents=True, exist_ok=True)
        for _, terrain, fallback_bgr in self.color_palette:
            if terrain in NOISE_PREFERRED_TERRAINS:
                continue
            if terrain in PER_BLOB_TERRAINS and self._find_pool_files(terrain):
                continue
            if self._find_single_file(terrain) is None:
                dummy = _make_fallback_texture(fallback_bgr, terrain, size=256)
                cv2.imwrite(str(self.textures_dir / f"{terrain}.png"), dummy)

    def _load_textures(self):
        for _, terrain, fallback_bgr in self.color_palette:
            fallback = _make_fallback_texture(fallback_bgr, terrain, size=512)

            # 1) 여러 장 풀(주로 cloud/) 확인
            pool_files = self._find_pool_files(terrain)
            pool_imgs = []
            for p in pool_files:
                img = cv2.imread(str(p), cv2.IMREAD_COLOR)
                if img is not None:
                    pool_imgs.append(img)

            # 2) 단일 파일 확인
            single_file = self._find_single_file(terrain)
            single_img = cv2.imread(str(single_file), cv2.IMREAD_COLOR) if single_file else None

            if pool_imgs:
                self.texture_pools[terrain] = pool_imgs
                self.textures[terrain] = pool_imgs[0]
            elif single_img is not None:
                self.textures[terrain] = single_img
                self.texture_pools[terrain] = [single_img]
            else:
                self.textures[terrain] = fallback
                self.texture_pools[terrain] = [fallback]

    def _build_base_layer(self, terrain: str, width: int, height: int) -> np.ndarray:
        tex = self.textures[terrain]
        if terrain in RESIZE_TERRAINS:
            return cv2.resize(tex, (width, height), interpolation=cv2.INTER_LINEAR)
        tile = cv2.resize(tex, (512, 512), interpolation=cv2.INTER_AREA)
        return _tile_to_size(tile, width, height)

    def _apply_per_blob(
        self,
        base_result: np.ndarray,
        mask: np.ndarray,
        terrain: str,
        seed: int | None = None,
    ) -> np.ndarray:
        pool = self.texture_pools.get(terrain) or [self.textures[terrain]]
        if len(pool) == 0:
            return base_result

        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
        if num_labels <= 1:
            return base_result

        rng = np.random.default_rng(seed)
        output = base_result.astype(np.float32).copy()

        for label_id in range(1, num_labels):
            area = int(stats[label_id, cv2.CC_STAT_AREA])
            if area < self.blob_min_area:
                continue

            x = int(stats[label_id, cv2.CC_STAT_LEFT])
            y = int(stats[label_id, cv2.CC_STAT_TOP])
            w = int(stats[label_id, cv2.CC_STAT_WIDTH])
            h = int(stats[label_id, cv2.CC_STAT_HEIGHT])

            # 덩어리마다 다른 구름 이미지 배정(재렌더링 시 일관성을 위해 시드 기반 셔플/선택)
            tex = pool[int(rng.integers(0, len(pool)))]
            patch = cv2.resize(tex, (w, h), interpolation=cv2.INTER_LINEAR).astype(np.float32)

            blob_mask = (labels[y : y + h, x : x + w] == label_id).astype(np.uint8) * 255
            ksize = max(9, (min(w, h) // 8) | 1)
            ksize = min(ksize, 31)
            soft_mask = cv2.GaussianBlur(blob_mask, (ksize, ksize), 0)
            alpha = (soft_mask.astype(np.float32) / 255.0)[..., None]

            roi = output[y : y + h, x : x + w]
            patch = _match_brightness(patch, roi, strength=0.35)
            output[y : y + h, x : x + w] = roi * (1.0 - alpha) + patch * alpha

        return np.clip(output, 0, 255).astype(np.uint8)
    

    def render(
        self,
        canvas_bgr: np.ndarray,
        out_path: str | Path = "landscape_out.png",
        color_threshold: float = 55.0,
        keep_edges: bool = True,
        seed: int | None = 42,
    ) -> np.ndarray:
        h, w = canvas_bgr.shape[:2]
        result = np.full((h, w, 3), (220, 215, 210), dtype=np.float32)
        canvas_i16 = canvas_bgr.astype(np.int16)

        for _, terrain, bgr in self.color_palette:
            target = np.array(bgr, dtype=np.int16)
            dist = np.linalg.norm(canvas_i16 - target, axis=2)
            mask = (dist < color_threshold).astype(np.uint8) * 255
            if cv2.countNonZero(mask) == 0:
                continue

            layer = self._build_base_layer(terrain, w, h).astype(np.float32)
            soft_mask = cv2.GaussianBlur(mask, (17, 17), 0)
            alpha = (soft_mask.astype(np.float32) / 255.0)[..., None]
            result = result * (1.0 - alpha) + layer * alpha

            if terrain in PER_BLOB_TERRAINS:
                current_u8 = np.clip(result, 0, 255).astype(np.uint8)
                result = self._apply_per_blob(current_u8, mask, terrain, seed=seed).astype(np.float32)

        out = np.clip(result, 0, 255).astype(np.uint8)

        if keep_edges:
            gray = cv2.cvtColor(canvas_bgr, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 70, 160)  # 임계값을 조금 높여 잔선 감소
            edge_mask = (edges > 0).astype(np.float32)[..., None] * 0.45  # 0.3~0.6 조절
            edge_color = np.array((50, 50, 50), dtype=np.float32)
            out = (out.astype(np.float32) * (1.0 - edge_mask) + edge_color * edge_mask).astype(np.uint8)


        cv2.imwrite(str(out_path), out)
        return out

    def save_capture_pair(
        self,
        canvas_bgr: np.ndarray,
        rendered_bgr: np.ndarray,
        out_dir: str | Path = "outputs",
        ) -> dict[str, Path]:
        out_path = Path(out_dir)
        out_path.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        sketch_file = out_path / f"{stamp}_sketch.png"
        result_file = out_path / f"{stamp}_landscape.png"
        compare_file = out_path / f"{stamp}_compare.png"

        h = min(canvas_bgr.shape[0], rendered_bgr.shape[0])
        sketch_resized = cv2.resize(canvas_bgr, (rendered_bgr.shape[1], h), interpolation=cv2.INTER_AREA)
        result_resized = cv2.resize(rendered_bgr, (rendered_bgr.shape[1], h), interpolation=cv2.INTER_AREA)

        divider = np.full((h, 6, 3), 235, dtype=np.uint8)
        compare = np.hstack([sketch_resized, divider, result_resized])

        cv2.imwrite(str(sketch_file), sketch_resized)
        cv2.imwrite(str(result_file), result_resized)
        cv2.imwrite(str(compare_file), compare)

        return {
            "sketch": sketch_file,
            "landscape": result_file,
            "compare": compare_file,
        }

