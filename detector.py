from ultralytics import YOLO
import cv2
import os
import config


class HumanDetector:
    """
    โมดูลหลักสำหรับ detect คนด้วย YOLO
    จะดาวน์โหลด model อัตโนมัติถ้ายังไม่มีใน models/
    """

    PERSON_CLASS_ID = 0  # COCO dataset: class 0 = person

    def __init__(self):
        os.makedirs("models", exist_ok=True)
        print(f"[Detector] กำลังโหลด model: {config.MODEL_NAME} ...")
        # ultralytics จะดาวน์โหลดอัตโนมัติถ้าไม่มีไฟล์
        self.model = YOLO(config.MODEL_PATH)
        print(f"[Detector] โหลด model สำเร็จ ✅")

    def detect(self, frame) -> list[dict]:
        """
        รับ frame (numpy array จาก OpenCV)
        คืนค่า list ของ detection result เฉพาะ 'person'

        Returns:
            list of dict: [{ "bbox": (x1,y1,x2,y2), "confidence": float, "height_px": int }]
        """
        results = self.model(
            frame,
            classes=[self.PERSON_CLASS_ID],
            conf=config.CONFIDENCE_THRESHOLD,
            verbose=False,
        )

        detections = []
        for box in results[0].boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            confidence = float(box.conf[0])
            height_px = y2 - y1

            detections.append({
                "bbox": (x1, y1, x2, y2),
                "confidence": confidence,
                "height_px": height_px,
            })

        return detections
