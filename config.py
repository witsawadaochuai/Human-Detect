# ============================================================
# config.py — ตั้งค่าระบบ Human Detection Safety System
# ============================================================

# --- กล้อง ---
CAMERA_SOURCE = 1          # 0 = USB Webcam | "rtsp://..." = IP Camera

# --- YOLO Model ---
MODEL_NAME = "yolov8s.pt"   # yolov8n (เร็ว) | yolov8s (แนะนำ) | yolov8m (แม่น)
MODEL_PATH = f"models/{MODEL_NAME}"
CONFIDENCE_THRESHOLD = 0.5  # ค่า confidence ขั้นต่ำที่ยอมรับ (0.0 - 1.0)

# --- ระยะแจ้งเตือน ---
DANGER_DISTANCE_M = 2.0     # ระยะอันตราย (เมตร) — แจ้งเตือนเมื่อคนใกล้กว่านี้

# --- Camera Calibration (สำหรับประมาณระยะ) ---
# ค่า focal length โดยประมาณ (pixels) — ต้อง calibrate กับกล้องจริง
FOCAL_LENGTH_PX = 700       # ปรับตามกล้องที่ใช้
KNOWN_PERSON_HEIGHT_M = 1.7 # ความสูงเฉลี่ยของคน (เมตร)
KNOWN_PERSON_WIDTH_M = 0.5  # ความกว้างไหล่เฉลี่ย (เมตร) — ใช้ตอน bbox ถูกตัด

# --- Distance Estimation Tuning ---
TRUNCATION_MARGIN_PX = 5        # ห่างจากขอบเฟรมน้อยกว่านี้ถือว่า bbox ถูกตัด
SMOOTHING_WINDOW = 5            # จำนวนเฟรมที่ใช้เฉลี่ยระยะ (EMA)
SMOOTHING_ALPHA = 0.4           # น้ำหนักของค่าใหม่ใน EMA (0-1, น้อย=นิ่ง, มาก=ตอบสนองไว)
TRACK_IOU_THRESHOLD = 0.3       # IoU ขั้นต่ำในการจับคู่ track ข้ามเฟรม
TRACK_MAX_MISSING_FRAMES = 15   # ถ้า track หายเกินกี่เฟรมให้ลบทิ้ง

# --- Proximity Override (Fail-Safe) ---
# เมื่อ bbox ใหญ่/สูงมากในเฟรม = คนใกล้แน่นอน ไม่ต้องสน distance calculation
# หมายเหตุ: ปรับตาม FOV กล้อง + DANGER_DISTANCE_M จริง
BBOX_AREA_DANGER_RATIO = 0.40   # bbox กินพื้นที่เฟรมเกิน 40% → DANGER
BBOX_HEIGHT_DANGER_RATIO = 0.85 # bbox สูงเกิน 85% ของเฟรม → DANGER
SIDE_TRUNCATION_DANGER = True   # bbox ติดขอบซ้าย/ขวา + สูงเกินครึ่งเฟรม → DANGER
SIDE_CUT_HEIGHT_RATIO = 0.70    # ติดขอบซ้าย/ขวา + สูงเกินเท่านี้ → DANGER

# --- Ground Plane (optional, แม่นกว่าถ้า calibrate ได้) ---
USE_GROUND_PLANE = False        # True = ใช้ตำแหน่งเท้าในภาพคำนวณระยะ
CAMERA_HEIGHT_M = 2.5           # ความสูงกล้องจากพื้น (เมตร)
HORIZON_Y_RATIO = 0.5           # ตำแหน่ง horizon ในเฟรม (0=บนสุด, 1=ล่างสุด)

# --- Display ---
SHOW_VIDEO = True           # True = แสดง video window | False = รันแบบ headless
WINDOW_NAME = "Human Detection - Safety System"

# --- Logging ---
ENABLE_LOG = True
LOG_FILE = "logs/detection.log"
