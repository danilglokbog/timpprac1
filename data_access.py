from datetime import datetime
from typing import List, Dict, Optional, Any

class DataAccessLayer:
    def __init__(self):
        #тесты
        self.users_db: Dict[str, Dict[str, str]] = {
            "employee1": {"password": "123", "role": "employee"},
            "engineer1": {"password": "456", "role": "engineer"}
        }
        #тесты
        self.sensors_db: Dict[int, Dict[str, Any]] = {
            1: {"name": "Датчик угарного газа", "pdk": 20.0, "location": "Цех №1, пост №1", "status": "operational"},
            2: {"name": "Датчик метана", "pdk": 0.5, "location": "Цех №2, пост №3", "status": "operational"},
            3: {"name": "Датчик сероводорода", "pdk": 10.0, "location": "Цех №3, пост №2", "status": "maintenance"}
        }
        
        self.readings_db: List[Dict[str, Any]] = []
        self.prescriptions_db: List[Dict[str, Any]] = []
        
        self._next_reading_id = 1
        self._next_prescription_id = 1
    
    def find_user_by_login(self, login: str) -> Optional[Dict[str, str]]:
        if login in self.users_db:
            return self.users_db[login].copy()
        return None
    
    def save_user(self, login: str, password: str, role: str) -> bool:
        if login in self.users_db:
            return False
        self.users_db[login] = {"password": password, "role": role}
        return True
    
    def get_all_sensors(self) -> List[Dict[str, Any]]:
        return [{"id": sid, **sensor} for sid, sensor in self.sensors_db.items()]
    
    def get_sensor_by_id(self, sensor_id: int) -> Optional[Dict[str, Any]]:
        if sensor_id in self.sensors_db:
            return {"id": sensor_id, **self.sensors_db[sensor_id].copy()}
        return None
    
    def update_sensor_status(self, sensor_id: int, status: str) -> bool:
        if sensor_id in self.sensors_db:
            self.sensors_db[sensor_id]["status"] = status
            return True
        return False
    
    def update_sensor_pdk(self, sensor_id: int, new_pdk: float) -> bool:
        if sensor_id in self.sensors_db:
            self.sensors_db[sensor_id]["pdk"] = new_pdk
            return True
        return False
    
    def save_reading(self, sensor_id: int, value: float) -> int:
        reading = {
            "id": self._next_reading_id,
            "sensor_id": sensor_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "value": value
        }
        self.readings_db.append(reading)
        self._next_reading_id += 1
        return reading["id"]
    
    def get_last_reading(self, sensor_id: int) -> Optional[Dict[str, Any]]:
        readings_for_sensor = [r for r in self.readings_db if r["sensor_id"] == sensor_id]
        if readings_for_sensor:
            return readings_for_sensor[-1].copy()
        return None
    
    def get_readings_history(self, sensor_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        readings_for_sensor = [r for r in self.readings_db if r["sensor_id"] == sensor_id]
        return readings_for_sensor[-limit:][::-1]
    
    def save_prescription(self, sensor_id: int, text: str, responsible: str) -> int:
        prescription = {
            "id": self._next_prescription_id,
            "sensor_id": sensor_id,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "text": text,
            "status": "сформировано",
            "responsible": responsible
        }
        self.prescriptions_db.append(prescription)
        self._next_prescription_id += 1
        return prescription["id"]
    
    def get_prescriptions_by_status(self, status: str) -> List[Dict[str, Any]]:
        return [p.copy() for p in self.prescriptions_db if p["status"] == status]
    
    def get_all_prescriptions(self) -> List[Dict[str, Any]]:
        return [p.copy() for p in self.prescriptions_db]
    
    def update_prescription_status(self, presc_id: int, new_status: str) -> bool:
        for p in self.prescriptions_db:
            if p["id"] == presc_id:
                p["status"] = new_status
                return True
        return False