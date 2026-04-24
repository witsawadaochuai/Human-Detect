import config
from utils import log_event


class AlertSystem:
    """
    จัดการการแจ้งเตือนเมื่อตรวจพบคนในระยะอันตราย

    ตอนนี้: Print ออกหน้าจอ
    ต่อขยาย: เพิ่ม GPIO Relay, buzzer, LINE Notify, PLC signal ฯลฯ
    """

    def __init__(self):
        self.last_alert_state = False  # ติดตามว่าเคย alert ไปแล้วหรือยัง

    def trigger(self, distance_m: float, confidence: float):
        """
        เรียกเมื่อตรวจพบคนในระยะอันตราย

        Args:
            distance_m: ระยะห่างประมาณ (เมตร)
            confidence: ความมั่นใจของ model (0.0 - 1.0)
        """
        message = (
            f"⚠️  [DANGER] ตรวจพบคนในระยะอันตราย! "
            f"ระยะประมาณ: {distance_m:.1f}m "
            f"(threshold: {config.DANGER_DISTANCE_M}m) "
            f"| confidence: {confidence:.0%}"
        )
        print(message)

        if config.ENABLE_LOG:
            log_event(message)

        # ==========================================
        # TODO: ต่อขยาย — เพิ่มโค้ดส่งสัญญาณตรงนี้
        # ==========================================
        # self._trigger_relay()
        # self._send_plc_signal()
        # self._send_line_notify(message)

    def clear(self):
        """เรียกเมื่อไม่มีคนในระยะอันตรายแล้ว"""
        if self.last_alert_state:
            print("✅  [SAFE] พื้นที่ปลอดภัย — ไม่มีคนในระยะอันตราย")
            self.last_alert_state = False

    # ==========================================
    # ฟังก์ชันสำหรับต่อขยายในอนาคต
    # ==========================================

    def _trigger_relay(self):
        """TODO: ส่งสัญญาณ GPIO Relay เพื่อปิดเครื่องจักร"""
        # import RPi.GPIO as GPIO
        # GPIO.output(RELAY_PIN, GPIO.LOW)
        pass

    def _send_plc_signal(self):
        """TODO: ส่ง signal ผ่าน Modbus ไปยัง PLC"""
        # from pymodbus.client import ModbusTcpClient
        pass
