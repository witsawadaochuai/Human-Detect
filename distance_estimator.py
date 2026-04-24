import config


class DistanceEstimator:
    """
    ประมาณระยะห่างของคนจากกล้อง พร้อม proximity override

    Priority (fail-safe — เอนเอียงไปทาง 'ใกล้'):
      0. Proximity override: bbox ใหญ่/สูงมาก หรือ ติดขอบหลายด้าน → DANGER ทันที
      1. Height-based: เห็นคนเต็มตัว
      2. Width-based:  bbox ถูกตัดบน/ล่างแต่เห็นไหล่ครบ
      3. Ground-plane: ใช้ตำแหน่งเท้า (ถ้า calibrate)
      4. Fallback:     คำนวณไม่ได้ → assume DANGER

    คืนค่า dict { distance, confidence, method, force_danger }
    """

    def __init__(self, frame_height: int | None = None):
        self.focal_length = config.FOCAL_LENGTH_PX
        self.known_height = config.KNOWN_PERSON_HEIGHT_M
        self.known_width = config.KNOWN_PERSON_WIDTH_M
        self.frame_height = frame_height
        self.frame_width: int | None = None

    def set_frame_size(self, width: int, height: int):
        self.frame_width = width
        self.frame_height = height

    def estimate(self, bbox: tuple[int, int, int, int]) -> dict:
        x1, y1, x2, y2 = bbox
        height_px = y2 - y1
        width_px = x2 - x1

        if height_px <= 0 or width_px <= 0:
            return self._danger("invalid")

        proximity = self._check_proximity_override(bbox, height_px, width_px)
        if proximity is not None:
            return proximity

        truncated_top, truncated_bottom = self._check_truncation_vertical(y1, y2)
        vert_truncated = truncated_top or truncated_bottom

        if config.USE_GROUND_PLANE and not truncated_bottom and self.frame_height:
            ground_dist = self._estimate_ground_plane(y2)
            if ground_dist is not None:
                return {
                    "distance": round(ground_dist, 2),
                    "confidence": 0.85,
                    "method": "ground",
                    "force_danger": False,
                }

        if not vert_truncated:
            distance = (self.known_height * self.focal_length) / height_px
            aspect_ratio = height_px / width_px
            confidence = self._aspect_confidence(aspect_ratio)
            return {
                "distance": round(distance, 2),
                "confidence": confidence,
                "method": "height",
                "force_danger": False,
            }

        distance = (self.known_width * self.focal_length) / width_px
        return {
            "distance": round(distance, 2),
            "confidence": 0.5,
            "method": "width",
            "force_danger": False,
        }

    def is_in_danger_zone(self, distance_m: float) -> bool:
        return distance_m <= config.DANGER_DISTANCE_M

    def _check_proximity_override(self, bbox, height_px, width_px) -> dict | None:
        """Bbox ใหญ่/สูง/ติดขอบหลายด้าน = ใกล้แน่นอน → DANGER ไม่ต้องคำนวณระยะ"""
        if self.frame_height is None or self.frame_width is None:
            return None

        x1, _, x2, _ = bbox
        frame_area = self.frame_width * self.frame_height
        bbox_area = height_px * width_px
        area_ratio = bbox_area / frame_area
        height_ratio = height_px / self.frame_height

        if area_ratio >= config.BBOX_AREA_DANGER_RATIO:
            return self._danger(f"area_ratio={area_ratio:.0%}", confidence=0.95)

        if height_ratio >= config.BBOX_HEIGHT_DANGER_RATIO:
            return self._danger(f"height_ratio={height_ratio:.0%}", confidence=0.95)

        if config.SIDE_TRUNCATION_DANGER:
            margin = config.TRUNCATION_MARGIN_PX
            left_cut = x1 <= margin
            right_cut = x2 >= (self.frame_width - margin)
            if (left_cut or right_cut) and height_ratio >= config.SIDE_CUT_HEIGHT_RATIO:
                return self._danger("side_cut+tall", confidence=0.85)

        return None

    def _check_truncation_vertical(self, y1: int, y2: int) -> tuple[bool, bool]:
        if self.frame_height is None:
            return False, False
        m = config.TRUNCATION_MARGIN_PX
        return y1 <= m, y2 >= (self.frame_height - m)

    def _aspect_confidence(self, aspect_ratio: float) -> float:
        if 2.5 <= aspect_ratio <= 4.0:
            return 0.9
        if 2.0 <= aspect_ratio <= 4.5:
            return 0.7
        return 0.4

    def _estimate_ground_plane(self, foot_y: int) -> float | None:
        if self.frame_height is None:
            return None
        horizon_y = config.HORIZON_Y_RATIO * self.frame_height
        delta = foot_y - horizon_y
        if delta <= 1:
            return None
        return (config.CAMERA_HEIGHT_M * self.focal_length) / delta

    def _danger(self, reason: str, confidence: float = 0.9) -> dict:
        """Force DANGER state — ใช้ตอนคำนวณระยะไม่ได้แต่รู้ว่าใกล้"""
        return {
            "distance": 0.5,  # เซ็ตเป็นค่าน้อยกว่า DANGER_DISTANCE_M
            "confidence": confidence,
            "method": f"force:{reason}",
            "force_danger": True,
        }
