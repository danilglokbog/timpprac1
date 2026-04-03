from typing import Optional, List, Dict, Any, Tuple
from data_access import DataAccessLayer

class BusinessLogicLayer:
    def __init__(self, data_access: DataAccessLayer):
        self.data = data_access
        self.current_user: Optional[Dict[str, str]] = None
        self.current_login: Optional[str] = None
    
    def authenticate(self, login: str, password: str) -> Tuple[bool, str]:
        user = self.data.find_user_by_login(login)
        if user is None:
            return False, "Пользователь с таким логином не найден"
        if user["password"] != password:
            return False, "Неверный пароль"
        self.current_user = user
        self.current_login = login
        return True, user["role"]
    
    def register(self, login: str, password: str, role: str = "employee") -> Tuple[bool, str]:
        existing = self.data.find_user_by_login(login)
        if existing:
            return False, "Пользователь с таким логином уже существует"
        if not login or not password:
            return False, "Логин и пароль не могут быть пустыми"
        if role not in ["employee", "engineer"]:
            return False, "Некорректная роль. Доступны: employee, engineer"
        success = self.data.save_user(login, password, role)
        if success:
            role_text = "сотрудник" if role == "employee" else "инженер по охране труда"
            return True, f"Пользователь {login} успешно зарегистрирован с ролью: {role_text}"
        return False, "Ошибка при регистрации"
    
    def logout(self) -> None:
        self.current_user = None
        self.current_login = None
    
    def is_authenticated(self) -> bool:
        return self.current_user is not None
    
    def get_current_role(self) -> Optional[str]:
        if self.current_user:
            return self.current_user["role"]
        return None
    
    def get_current_login(self) -> Optional[str]:
        return self.current_login
    
    def has_permission(self, action: str) -> bool:
        if not self.current_user:
            return False
        role = self.current_user["role"]
        
        if role == "engineer":
            return True
        elif role == "employee":
            allowed_actions = ["view_sensors", "view_own_readings"]
            return action in allowed_actions
        return False
    
    def filter_sensors_by_role(self, sensors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not self.current_user:
            return []
        role = self.current_user["role"]
        if role == "engineer":
            return sensors
        elif role == "employee":
            return [s for s in sensors if s.get("status") == "operational"]
        return []
    
    def process_reading(self, sensor_id: int, raw_value: float) -> float:
        if raw_value < 0:
            return 0.0
        return round(raw_value, 2)
    
    def add_reading(self, sensor_id: int, raw_value: float) -> Tuple[bool, str]:
        sensor = self.data.get_sensor_by_id(sensor_id)
        if not sensor:
            return False, f"Датчик с id {sensor_id} не найден"
        
        processed_value = self.process_reading(sensor_id, raw_value)
        reading_id = self.data.save_reading(sensor_id, processed_value)
        
        self._check_threshold_and_generate_prescription(sensor_id, processed_value)
        
        return True, f"Показание добавлено. ID: {reading_id}, значение: {processed_value}"
    
    def _check_threshold_and_generate_prescription(self, sensor_id: int, value: float) -> Optional[int]:
        sensor = self.data.get_sensor_by_id(sensor_id)
        if not sensor:
            return None
        
        pdk = sensor.get("pdk", float('inf'))
        if value > pdk:
            text = f"Превышение ПДК на датчике '{sensor['name']}' (локация: {sensor['location']}). " \
                   f"Измеренное значение: {value}, ПДК: {pdk}. Требуется немедленное принятие мер."
            responsible = "Инженер по охране труда"
            presc_id = self.data.save_prescription(sensor_id, text, responsible)
            return presc_id
        return None
    
    def check_readings_for_exceeding(self) -> List[Dict[str, Any]]:
        exceeding_readings = []
        sensors = self.data.get_all_sensors()
        for sensor in sensors:
            sensor_id = sensor["id"]
            last_reading = self.data.get_last_reading(sensor_id)
            if last_reading:
                value = last_reading["value"]
                pdk = sensor.get("pdk", float('inf'))
                if value > pdk:
                    exceeding_readings.append({
                        "sensor_id": sensor_id,
                        "sensor_name": sensor["name"],
                        "value": value,
                        "pdk": pdk,
                        "timestamp": last_reading["timestamp"]
                    })
        return exceeding_readings
    
    def get_sensor_readings(self, sensor_id: int) -> Tuple[bool, Any]:
        if not self.has_permission("view_sensors"):
            return False, "У вас нет прав на просмотр показаний датчиков"
        
        sensor = self.data.get_sensor_by_id(sensor_id)
        if not sensor:
            return False, f"Датчик с id {sensor_id} не найден"
        
        if self.get_current_role() == "employee" and sensor.get("status") != "operational":
            return False, "У вас нет доступа к этому датчику (он не в рабочем состоянии)"
        
        last_reading = self.data.get_last_reading(sensor_id)
        if last_reading:
            return True, {"sensor": sensor, "reading": last_reading}
        return True, {"sensor": sensor, "reading": None}
    
    def get_available_sensors(self) -> List[Dict[str, Any]]:
        all_sensors = self.data.get_all_sensors()
        return self.filter_sensors_by_role(all_sensors)
    
    def update_sensor_pdk(self, sensor_id: int, new_pdk: float) -> Tuple[bool, str]:
        if not self.has_permission("change_pdk"):
            return False, "Только инженер по охране труда может изменять ПДК"
        
        sensor = self.data.get_sensor_by_id(sensor_id)
        if not sensor:
            return False, f"Датчик с id {sensor_id} не найден"
        
        self.data.update_sensor_pdk(sensor_id, new_pdk)
        return True, f"ПДК для датчика '{sensor['name']}' изменена на {new_pdk}"
    
    def fix_inspection(self, sensor_id: int, notes: str) -> Tuple[bool, str]:
        if not self.has_permission("fix_inspection"):
            return False, "Только инженер по охране труда может фиксировать проверки"
        
        sensor = self.data.get_sensor_by_id(sensor_id)
        if not sensor:
            return False, f"Датчик с id {sensor_id} не найден"
        
        self.data.update_sensor_status(sensor_id, "operational")
        
        text = f"Проверка оборудования: {notes}. Проверка проведена на датчике '{sensor['name']}'."
        responsible = self.current_login if self.current_login else "неизвестно"
        presc_id = self.data.save_prescription(sensor_id, text, "проверка завершена")
        
        return True, f"Проверка зафиксирована. ID записи: {presc_id}"
    
    def get_prescriptions(self) -> List[Dict[str, Any]]:
        if not self.has_permission("view_prescriptions"):
            return []
        return self.data.get_all_prescriptions()
    
    def create_user(self, login: str, password: str, role: str) -> Tuple[bool, str]:
        if not self.has_permission("create_user"):
            return False, "Только инженер по охране труда может создавать новых пользователей"
        return self.register(login, password, role)