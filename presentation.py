from typing import Optional
from business_logic import BusinessLogicLayer

class PresentationLayer:
    def __init__(self, business_logic: BusinessLogicLayer):
        self.bll = business_logic
    
    def clear_screen(self):
        print("\n" * 2)
    
    def show_menu(self):
        role = self.bll.get_current_role()
        role_text = "Инженер по охране труда" if role == "engineer" else "Сотрудник"
        print("Безопасность в промышленности и производстве")
        print(f"  Текущий пользователь: {self.bll.get_current_login()}")
        print(f"  Роль: {role_text}")
        print("1. Просмотр списка датчиков и их статусов")
        print("2. Запрос показаний датчика")
        print("3. Добавить новое показание (симуляция данных с датчика)")
        if role == "engineer":
            print("4. Изменить ПДК датчика")
            print("5. Зафиксировать проверку оборудования")
            print("6. Просмотр предписаний")
            print("7. Создать нового пользователя")
        print("0. Выход из системы")
        print("-" * 60)
    
    def show_login_menu(self):
        print("Безопасность в промышленности и производстве")
        print("1. Вход в систему")
        print("2. Регистрация")
        print("0. Выход")
        print("-" * 60)
    
    def do_login(self) -> bool:
        print("\nВход в систему")
        login = input("Логин: ")
        password = input("Пароль: ")
        
        success, result = self.bll.authenticate(login, password)
        if success:
            print(f"Успешный вход! Роль: {result}")
            return True
        else:
            print(f"Ошибка: {result}")
            return False
    
    def do_register(self) -> bool:
        print("\nРегистрация")
        login = input("Придумайте логин: ")
        password = input("Придумайте пароль: ")
        
        print("\nВыберите роль:")
        print("1. Сотрудник (только просмотр)")
        print("2. Инженер по охране труда (полный доступ)")
        role_choice = input("Ваш выбор (1 или 2): ")
        
        if role_choice == "1":
            role = "employee"
        elif role_choice == "2":
            role = "engineer"
        else:
            print("Ошибка: неверный выбор роли")
            return False
        
        success, result = self.bll.register(login, password, role)
        print(result)
        return success
    
    def show_sensors_list(self):
        print("\n--- СПИСОК ДАТЧИКОВ ---")
        sensors = self.bll.get_available_sensors()
        if not sensors:
            print("Нет доступных датчиков.")
            return
        
        print(f"{'ID':<5} {'Название':<30} {'Статус':<15} {'ПДК':<10} {'Локация':<25}")
        print("-" * 85)
        for s in sensors:
            status_display = s.get("status", "unknown")
            if status_display == "operational":
                status_display = "РАБОТАЕТ"
            elif status_display == "maintenance":
                status_display = "ТРЕБУЕТ ОБСЛУЖИВАНИЯ"
            elif status_display == "broken":
                status_display = "НЕ РАБОТАЕТ"
            print(f"{s['id']:<5} {s['name']:<30} {status_display:<15} {s.get('pdk', 'N/A'):<10} {s.get('location', 'N/A'):<25}")
    
    def request_sensor_reading(self):
        print("\n--- ЗАПРОС ПОКАЗАНИЙ ДАТЧИКА ---")
        try:
            sensor_id = int(input("Введите ID датчика: "))
        except ValueError:
            print("Ошибка: ID должен быть числом")
            return
        
        success, result = self.bll.get_sensor_readings(sensor_id)
        if not success:
            print(f"Ошибка: {result}")
            return
        
        sensor = result["sensor"]
        reading = result["reading"]
        
        print(f"\nДатчик: {sensor['name']}")
        print(f"Локация: {sensor.get('location', 'N/A')}")
        print(f"Статус: {sensor.get('status', 'N/A')}")
        print(f"ПДК: {sensor.get('pdk', 'N/A')}")
        if reading:
            print(f"Последнее показание: {reading['value']}")
            print(f"Время измерения: {reading['timestamp']}")
            
            if reading['value'] > sensor.get('pdk', float('inf')):
                print("ВНИМАНИЕ: ПРЕВЫШЕНИЕ ПДК!")
        else:
            print("Показаний для этого датчика пока нет.")
    
    def add_simulated_reading(self):
        print("\nДОБАВЛЕНИЕ ПОКАЗАНИЯ ДАТЧИКА")
        try:
            sensor_id = int(input("Введите ID датчика: "))
            value = float(input("Введите значение показания: "))
        except ValueError:
            print("Ошибка: ID должен быть числом, значение - числом с плавающей точкой")
            return
        
        success, result = self.bll.add_reading(sensor_id, value)
        print(result if success else f"Ошибка: {result}")
    
    def fix_inspection(self):
        print("\nФИКСАЦИЯ ПРОВЕРКИ ОБОРУДОВАНИЯ")
        try:
            sensor_id = int(input("Введите ID датчика, который был проверен: "))
        except ValueError:
            print("Ошибка: ID должен быть числом")
            return
        
        notes = input("Введите заметки о проверке: ")
        success, result = self.bll.fix_inspection(sensor_id, notes)
        print(result)
    
    def change_sensor_pdk(self):
        print("\nИЗМЕНЕНИЕ ПДК ДАТЧИКА")
        try:
            sensor_id = int(input("Введите ID датчика: "))
            new_pdk = float(input("Введите новое значение ПДК: "))
        except ValueError:
            print("Ошибка: ID должен быть числом, ПДК - числом с плавающей точкой")
            return
        
        success, result = self.bll.update_sensor_pdk(sensor_id, new_pdk)
        print(result)
    
    def show_prescriptions(self):
        print("\nСПИСОК ПРЕДПИСАНИЙ")
        prescriptions = self.bll.get_prescriptions()
        if not prescriptions:
            print("Нет предписаний.")
            return
        
        for p in prescriptions:
            print(f"ID: {p['id']} | Дата: {p['date']} | Статус: {p['status']}")
            print(f"  Датчик ID: {p['sensor_id']} | Ответственный: {p['responsible']}")
            print(f"  Текст: {p['text']}")
            print("-" * 50)
    
    def create_new_user(self):
        print("\n--- СОЗДАНИЕ НОВОГО ПОЛЬЗОВАТЕЛЯ ---")
        login = input("Логин нового пользователя: ")
        password = input("Пароль: ")
        print("Роли: 1 - сотрудник, 2 - инженер по охране труда")
        role_choice = input("Выберите роль (1 или 2): ")
        
        if role_choice == "1":
            role = "employee"
        elif role_choice == "2":
            role = "engineer"
        else:
            print("Ошибка: неверный выбор роли")
            return
        
        success, result = self.bll.create_user(login, password, role)
        print(result)
    
    def run(self):
        while True:
            self.show_login_menu()
            choice = input("Выберите действие: ")
            
            if choice == "1":
                if self.do_login():
                    self.main_loop()
            elif choice == "2":
                self.do_register()
            elif choice == "0":
                print("До свидания!")
                break
            else:
                print("Неверный выбор. Попробуйте снова.")
    
    def main_loop(self):
        while self.bll.is_authenticated():
            self.clear_screen()
            self.show_menu()
            choice = input("Выберите действие: ")
            
            if choice == "1":
                self.show_sensors_list()
            elif choice == "2":
                self.request_sensor_reading()
            elif choice == "3":
                self.add_simulated_reading()
            elif choice == "4" and self.bll.get_current_role() == "engineer":
                self.change_sensor_pdk()
            elif choice == "5" and self.bll.get_current_role() == "engineer":
                self.fix_inspection()
            elif choice == "6" and self.bll.get_current_role() == "engineer":
                self.show_prescriptions()
            elif choice == "7" and self.bll.get_current_role() == "engineer":
                self.create_new_user()
            elif choice == "0":
                self.bll.logout()
                print("Выход из системы выполнен.")
                break
            else:
                print("Неверный выбор. Попробуйте снова.")
            
            input("\nНажмите Enter чтобы продолжить")