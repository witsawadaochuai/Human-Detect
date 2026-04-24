import os
import datetime
import config


def log_event(message: str):
    """บันทึก event ลงไฟล์ log พร้อม timestamp"""
    os.makedirs("logs", exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] {message}\n"

    with open(config.LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_line)


def draw_detections(frame, detections: list[dict], danger_threshold: float):
    """
    วาด bounding box + ข้อมูลระยะ + ความเชื่อมั่นลงบน frame

    Args:
        frame: OpenCV frame (numpy array)
        detections: list of dict ที่มี bbox, distance, distance_confidence,
                    method, track_id, confidence
        danger_threshold: ระยะอันตราย (เมตร)
    """
    import cv2

    for det in detections:
        x1, y1, x2, y2 = det["bbox"]
        dist = det["distance"]
        dconf = det.get("distance_confidence", 1.0)
        method = det.get("method", "?")
        track_id = det.get("track_id", -1)
        forced = det.get("force_danger", False)

        in_danger = forced or dist <= danger_threshold
        # forced → แดงเข้ม, danger+ชัวร์ → แดง, danger+ไม่ชัวร์ → ส้ม, safe → เขียว
        if forced:
            color = (0, 0, 200)
        elif in_danger and dconf >= 0.4:
            color = (0, 0, 255)
        elif in_danger:
            color = (0, 165, 255)
        else:
            color = (0, 255, 0)

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        spread = max(0.2, dist * (1 - dconf) * 0.5)
        if forced:
            label_top = f"#{track_id} NEAR!"
        else:
            label_top = f"#{track_id} {dist:.1f}m (±{spread:.1f})"
        label_bot = f"{method} dconf={dconf:.0%}"

        cv2.putText(frame, label_top, (x1, y1 - 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        cv2.putText(frame, label_bot, (x1, y1 - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1)

    return frame
