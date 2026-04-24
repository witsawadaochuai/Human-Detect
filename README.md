# 🏭 Human Detection Safety System

ระบบตรวจจับคนด้วย YOLOv8 สำหรับเตือนภัยในโรงงาน
ประมาณระยะแบบ multi-method + tracking + fail-safe override
ให้ทำงานได้แม้กล้องเห็นคนไม่เต็มตัว

---

## 📁 Project Structure

```
Human Detect/
├── main.py                  # จุดเริ่มต้นรันระบบ
├── detector.py              # YOLO person detection
├── distance_estimator.py    # คำนวณระยะ (height / width / ground / proximity override)
├── tracker.py               # IoU tracker + EMA smoothing ข้ามเฟรม
├── alert.py                 # จัดการการแจ้งเตือน (print / buzzer / relay)
├── config.py                # พารามิเตอร์ทั้งหมด
├── utils.py                 # ฟังก์ชันวาดผล + log
├── requirements.txt
├── models/                  # YOLO weights (ดาวน์โหลดอัตโนมัติ)
├── logs/                    # log files
└── README.md
```

---

## ⚙️ Requirements

- Python 3.10+ (ใช้ syntax `int | None`)
- กล้อง USB หรือ IP Camera (RTSP)
- GPU (แนะนำ) หรือ CPU สำหรับ prototype

---

## 🚀 Quick Start

### 1. ติดตั้ง Dependencies

```bash
pip install -r requirements.txt
```

YOLO weights จะดาวน์โหลดอัตโนมัติตอนรันครั้งแรก เก็บไว้ที่ `models/yolov8s.pt`

### 2. ปรับ config

แก้ `config.py` ตามสภาพจริง — ค่าหลักที่ต้องดู:

```python
CAMERA_SOURCE = 0              # 0 = USB, "rtsp://..." = IP Camera
DANGER_DISTANCE_M = 2.0        # ระยะแจ้งเตือน (เมตร)
FOCAL_LENGTH_PX = 700          # ต้อง calibrate กับกล้องจริง
BBOX_AREA_DANGER_RATIO = 0.40  # bbox ใหญ่แค่ไหนถึงนับว่า "ใกล้"
```

### 3. รัน

```bash
python main.py
```

กด `q` ออก

---

## 📏 วิธีประมาณระยะ

ระบบเลือกวิธีคำนวณอัตโนมัติตามคุณภาพของ bbox (เอนเอียงไปทาง fail-safe):

| Priority | Method | เงื่อนไข | แม่นยำ |
|---|---|---|---|
| 0 | **Proximity override** | bbox กินพื้นที่ ≥ 40% หรือสูง ≥ 85% เฟรม | force DANGER |
| 1 | **Height-based** | เห็นคนเต็มตัว (ไม่ติดขอบบน-ล่าง) | ±15-25% |
| 2 | **Width-based** | bbox ถูกตัดบน/ล่าง (ยืนใกล้/ก้ม) | ±25-40% |
| 3 | **Ground-plane** | เปิด `USE_GROUND_PLANE` + calibrate | ±10-20% |
| 4 | **Force DANGER** | ติดขอบซ้าย/ขวา + สูงเกิน 70% เฟรม | fail-safe |

สูตรพื้นฐาน:
```
distance = (known_size × focal_length) / bbox_size_px
```

**Temporal smoothing:** EMA (α=0.4) ข้ามเฟรมผ่าน IoU tracker ลด jitter ของระยะ

**Distance confidence:** ทุกการประมาณคืนค่า confidence (0-1) ระบบจะ trigger alert เฉพาะตอน confidence ≥ 40% (ยกเว้น proximity override ที่ bypass)

---

## 🎯 Calibration

### Focal Length

**วิธีง่ายที่สุด:**
1. ให้คนสูง 1.7m ยืนห่าง **2m** จากกล้อง
2. วัด bbox height (pixels) จาก log
3. `FOCAL_LENGTH_PX = bbox_height_px × 2.0 / 1.7`

### Proximity Threshold

ถ้า alert ไว/ช้าไป:
1. ยืนที่ระยะ `DANGER_DISTANCE_M` พอดี
2. ดูค่า `area_ratio` ใน log
3. ตั้ง `BBOX_AREA_DANGER_RATIO` ให้สูงกว่าเลขนั้นเล็กน้อย

---

## 🔧 การต่อขยาย

| Feature | ไฟล์ |
|---|---|
| เปลี่ยนระยะแจ้งเตือน | `config.py` → `DANGER_DISTANCE_M` |
| ปรับความไวของ proximity | `config.py` → `BBOX_*_DANGER_RATIO` |
| เปลี่ยนความเร็วของ smoothing | `config.py` → `SMOOTHING_ALPHA` |
| ส่งสัญญาณ Relay/PLC/MQTT | `alert.py` |
| บันทึก log เหตุการณ์ | `utils.py` |
| เปลี่ยน YOLO model | `config.py` → `MODEL_NAME` |

---

## ⚠️ Safety Notice

> **ระบบนี้เป็น Monitoring / Advisory Layer เท่านั้น**
>
> **ห้ามใช้เป็นตัวตัดสินใจหยุดเครื่องจักรโดยลำพัง** — ใช้กล้องเดียวประมาณระยะด้วย bbox มี error ±15-30% และไม่ผ่าน certification ตาม ISO 13849 / IEC 61508
>
> **การใช้งานที่ปลอดภัย:**
> - แจ้งเตือน / เก็บสถิติ / trigger บันทึก CCTV
> - **Early-warning layer** เสริม safety light curtain ของจริง (SICK, Keyence, Banner, Pilz)
> - ส่ง advisory signal ไป PLC (ไม่ใช่สั่งหยุดตรง)
>
> การคุมเครื่องจักรจริงต้องใช้อุปกรณ์ safety-rated (PLe / SIL3)

---

## 📦 Dependencies

| Package | ใช้ทำอะไร |
|---|---|
| `ultralytics` | YOLOv8 model (โหลด + inference) |
| `opencv-python` | Video capture & display |
| `numpy` | Array ops (มาจาก ultralytics/opencv) |

Tracker และ EMA smoothing เขียนเองด้วย stdlib — ไม่มี dependency เพิ่ม
