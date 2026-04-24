import config


class Track:
    __slots__ = ("id", "bbox", "smoothed_distance", "confidence", "method", "missing")

    def __init__(self, track_id: int, bbox, distance: float, confidence: float, method: str):
        self.id = track_id
        self.bbox = bbox
        self.smoothed_distance = distance
        self.confidence = confidence
        self.method = method
        self.missing = 0

    def update(self, bbox, distance: float, confidence: float, method: str):
        self.bbox = bbox
        self.method = method
        self.confidence = confidence
        if distance == float("inf"):
            return
        if self.smoothed_distance == float("inf"):
            self.smoothed_distance = distance
        else:
            a = config.SMOOTHING_ALPHA
            self.smoothed_distance = a * distance + (1 - a) * self.smoothed_distance
        self.missing = 0


class HumanTracker:
    """
    IoU-based tracker — จับคู่ detection ใหม่กับ track เดิมข้ามเฟรม
    เพื่อให้ smoothing ระยะ (EMA) ทำงานได้ถูกคน
    """

    def __init__(self):
        self.tracks: dict[int, Track] = {}
        self._next_id = 0

    def update(self, detections: list[dict]) -> list[dict]:
        """
        Args:
            detections: list of { bbox, confidence, distance, distance_confidence, method }

        Returns:
            list ของ detection ที่เพิ่ม track_id และเปลี่ยน distance เป็นค่า smoothed แล้ว
        """
        unmatched_dets = list(range(len(detections)))
        unmatched_tracks = set(self.tracks.keys())
        matches: list[tuple[int, int]] = []

        pairs = []
        for det_idx, det in enumerate(detections):
            for track_id, track in self.tracks.items():
                iou = self._iou(det["bbox"], track.bbox)
                if iou >= config.TRACK_IOU_THRESHOLD:
                    pairs.append((iou, det_idx, track_id))

        pairs.sort(reverse=True)
        used_dets = set()
        used_tracks = set()
        for iou, det_idx, track_id in pairs:
            if det_idx in used_dets or track_id in used_tracks:
                continue
            matches.append((det_idx, track_id))
            used_dets.add(det_idx)
            used_tracks.add(track_id)

        for det_idx, track_id in matches:
            det = detections[det_idx]
            self.tracks[track_id].update(
                det["bbox"], det["distance"], det["distance_confidence"], det["method"]
            )
            unmatched_dets.remove(det_idx)
            unmatched_tracks.discard(track_id)

        for det_idx in unmatched_dets:
            det = detections[det_idx]
            track_id = self._next_id
            self._next_id += 1
            self.tracks[track_id] = Track(
                track_id, det["bbox"], det["distance"],
                det["distance_confidence"], det["method"],
            )
            matches.append((det_idx, track_id))

        for track_id in unmatched_tracks:
            self.tracks[track_id].missing += 1

        stale = [tid for tid, t in self.tracks.items()
                 if t.missing > config.TRACK_MAX_MISSING_FRAMES]
        for tid in stale:
            del self.tracks[tid]

        result = []
        for det_idx, track_id in sorted(matches):
            det = detections[det_idx]
            track = self.tracks[track_id]
            result.append({
                **det,
                "track_id": track_id,
                "distance": round(track.smoothed_distance, 2),
            })
        return result

    @staticmethod
    def _iou(a, b) -> float:
        ax1, ay1, ax2, ay2 = a
        bx1, by1, bx2, by2 = b
        ix1, iy1 = max(ax1, bx1), max(ay1, by1)
        ix2, iy2 = min(ax2, bx2), min(ay2, by2)
        iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
        inter = iw * ih
        if inter == 0:
            return 0.0
        area_a = (ax2 - ax1) * (ay2 - ay1)
        area_b = (bx2 - bx1) * (by2 - by1)
        union = area_a + area_b - inter
        return inter / union if union > 0 else 0.0
