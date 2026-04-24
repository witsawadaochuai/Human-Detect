"""
main.py — Human Detection Safety System
========================================
รันระบบตรวจจับคนด้วย YOLO
เมื่อตรวจพบคนในระยะ <= DANGER_DISTANCE_M จะแจ้งเตือนทันที

Usage:
    python main.py
"""

import cv2
import sys
import config
from detector import HumanDetector
from distance_estimator import DistanceEstimator
from tracker import HumanTracker
from alert import AlertSystem
from utils import draw_detections


def main():
    print("=" * 50)
    print("  🏭 Human Detection Safety System")
    print(f"  ระยะแจ้งเตือน: {config.DANGER_DISTANCE_M} เมตร")
    print(f"  กล้อง: {config.CAMERA_SOURCE}")
    print("=" * 50)

    detector = HumanDetector()
    estimator = DistanceEstimator()
    tracker = HumanTracker()
    alert = AlertSystem()

    print(f"\n[Main] กำลังเปิดกล้อง: {config.CAMERA_SOURCE} ...")
    cap = cv2.VideoCapture(config.CAMERA_SOURCE)

    if not cap.isOpened():
        print("[Error] ไม่สามารถเปิดกล้องได้ ตรวจสอบ CAMERA_SOURCE ใน config.py")
        sys.exit(1)

    print("[Main] เริ่มระบบแล้ว กด 'q' เพื่อออก\n")

    frame_size_set = False

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[Error] อ่าน frame ไม่ได้ กล้องอาจหลุด")
            break

        if not frame_size_set:
            h, w = frame.shape[:2]
            estimator.set_frame_size(w, h)
            frame_size_set = True

        raw_detections = detector.detect(frame)

        enriched = []
        for det in raw_detections:
            est = estimator.estimate(det["bbox"])
            enriched.append({
                **det,
                "distance": est["distance"],
                "distance_confidence": est["confidence"],
                "method": est["method"],
                "force_danger": est.get("force_danger", False),
            })

        tracked = tracker.update(enriched)

        danger_found = False
        for det in tracked:
            dist = det["distance"]
            dconf = det["distance_confidence"]
            forced = det.get("force_danger", False)
            in_danger = forced or estimator.is_in_danger_zone(dist)

            status = "🔴 DANGER" if in_danger else "🟢 SAFE"
            dist_text = "NEAR" if forced else f"{dist:.1f}m"
            print(
                f"  [{status}] id={det['track_id']} "
                f"ระยะ: {dist_text} (±{(1-dconf)*100:.0f}%) "
                f"method={det['method']} det_conf={det['confidence']:.0%}"
            )

            if in_danger and (forced or dconf >= 0.4):
                danger_found = True
                alert.trigger(dist, det["confidence"])

        if not danger_found and tracked:
            alert.clear()

        if config.SHOW_VIDEO:
            annotated = draw_detections(frame, tracked, config.DANGER_DISTANCE_M)
            cv2.imshow(config.WINDOW_NAME, annotated)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                print("\n[Main] ออกจากระบบ...")
                break

    cap.release()
    cv2.destroyAllWindows()
    print("[Main] ปิดระบบเรียบร้อย ✅")


if __name__ == "__main__":
    main()
