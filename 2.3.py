import csv
from dataclasses import dataclass
from enum import Enum
from datetime import datetime

# 1. Перелічуваний тип (Enum)
class TechStack(Enum):
    PYTHON = "Python (Backend)"
    JAVASCRIPT = "JavaScript (Frontend)"
    DATA_SCIENCE = "Data Science"
    DESIGN = "UI/UX Design"

# 2. Базовий клас
class Project:
    def __init__(self, name: str, stack: TechStack, deadline: datetime):
        self.name = name
        self.stack = stack
        # Валідація дати (Архітектурний краш-тест)
        if deadline < datetime.now():
            raise ValueError(f"Проєкт '{name}': дедлайн не може бути в минулому!")
        self.deadline = deadline
        self._base_income = 0.0  # Захищений атрибут

    @property
    def income(self) -> float:
        return self.calculate_profit()

    def calculate_profit(self) -> float:
        """Метод, який буде поліморфно перевизначено"""
        return self._base_income

    def get_info(self) -> str:
        return f"Project: {self.name} | Stack: {self.stack.value} | Profit: {self.income} USD"

    # Специфіка: Перевизначення операторів порівняння (project1 > project2)
    def __gt__(self, other):
        if not isinstance(other, Project):
            return NotImplemented
        return self.income > other.income

    def __eq__(self, other):
        if not isinstance(other, Project):
            return NotImplemented
        return self.income == other.income

# 3. Класи-нащадки (Наслідування та Поліморфізм)
class HourlyProject(Project):
    def __init__(self, name: str, stack: TechStack, deadline: datetime, rate: float, hours: int):
        super().__init__(name, stack, deadline)
        # Валідація значень
        if rate <= 0 or hours <= 0:
            raise ValueError("Ставка та години повинні бути додатними!")
        self.rate = rate
        self.hours = hours

    def calculate_profit(self) -> float:
        # Поліморфізм: розрахунок для погодинної оплати
        return self.rate * self.hours

    def get_info(self) -> str:
        base_info = super().get_info()
        return f"[Hourly] {base_info} ({self.hours}h at ${self.rate}/h)"

class FixedPriceProject(Project):
    def __init__(self, name: str, stack: TechStack, deadline: datetime, budget: float):
        super().__init__(name, stack, deadline)
        if budget <= 0:
            raise ValueError("Бюджет фіксованого проєкту не може бути від'ємним!")
        self.budget = budget

    def calculate_profit(self) -> float:
        # Поліморфізм: фіксована ціна
        return self.budget

    def get_info(self) -> str:
        base_info = super().get_info()
        return f"[Fixed] {base_info}"

# 4. Клас-менеджер (Композиція)
class FreelanceDashboard:
    def __init__(self):
        self.__projects = []  # Інкапсульований список об'єктів

    def add_project(self, project: Project):
        self.__projects.append(project)
        print(f"Додано проєкт: {project.name}")

    def show_all(self):
        print("\n--- Список активних фріланс-проєктів ---")
        for p in self.__projects:
            print(p.get_info())

    # Специфіка: Експорт інвойсів у CSV
    def export_invoices(self, filename="invoices.csv"):
        try:
            with open(filename, mode='w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(["Project Name", "Tech Stack", "Deadline", "Total Profit (USD)"])
                for p in self.__projects:
                    writer.writerow([p.name, p.stack.value, p.deadline.strftime("%Y-%m-%d"), p.income])
            print(f"\nІнвойси успішно експортовано у файл: {filename}")
        except Exception as e:
            print(f"Помилка при експорті: {e}")

# 5. Блок демонстрації
if __name__ == "__main__":
    dashboard = FreelanceDashboard()

    try:
        # Створення проєктів
        p1 = HourlyProject("Web Scraper", TechStack.PYTHON, datetime(2026, 6, 1), rate=25, hours=40)
        p2 = FixedPriceProject("E-commerce UI", TechStack.DESIGN, datetime(2026, 5, 20), budget=1200)
        p3 = HourlyProject("Data Analysis", TechStack.DATA_SCIENCE, datetime(2026, 7, 15), rate=50, hours=10)

        # Додавання до менеджера
        dashboard.add_project(p1)
        dashboard.add_project(p2)
        dashboard.add_project(p3)

        # Вивід інформації
        dashboard.show_all()

        # Демонстрація порівняння (project1 > project2)
        print(f"\n--- Порівняння прибутковості ---")
        if p2 > p1:
            print(f"Проєкт '{p2.name}' прибутковіший за '{p1.name}'")
        else:
            print(f"Проєкт '{p1.name}' прибутковіший або рівний за ціною '{p2.name}'")

        # Експорт у CSV
        dashboard.export_invoices()

        # Демонстрація валідації (краш-тест: минула дата)
        print("\n--- Спроба створити неможливий проєкт ---")
        fail_project = Project("Old Task", TechStack.JAVASCRIPT, datetime(2020, 1, 1))

    except ValueError as e:
        print(f"Помилка валідації: {e}")
    except Exception as e:
        print(f"Сталася непередбачувана помилка: {e}")