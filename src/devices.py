import math
from collections import defaultdict
from datetime import datetime, date, timedelta

from serializable import Serializable


class Device(Serializable):
    table_name = "devices"

    def __init__(self, id: int, name: str, responsible_person: str, end_of_life: date,
                 first_maintenance: date, maintenance_interval: int, maintenance_cost: float):
        super().__init__(id)
        self.name = name
        self.responsible_person = responsible_person  # nur die id (E-Mail) des Nutzers
        self.end_of_life = end_of_life
        self.first_maintenance = first_maintenance
        self.next_maintenance = None  # nur gesetzt, wenn der Administrator den Termin ändert
        self.maintenance_interval = maintenance_interval
        self.maintenance_cost = maintenance_cost
        self.__creation_date = datetime.now()
        self.__last_update = datetime.now()

    def store_data(self):
        if self.maintenance_interval <= 0:
            raise ValueError("Das Wartungsintervall muss größer als 0 sein.")
        if self.end_of_life < self.first_maintenance:
            raise ValueError("End of Life darf nicht vor der ersten Wartung liegen.")
        if self.next_maintenance is not None and self.next_maintenance > self.end_of_life:
            raise ValueError("Die Wartung darf nicht nach End of Life liegen.")
        self.__last_update = datetime.now()
        super().store_data()

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "responsible_person": self.responsible_person,
                "end_of_life": self.end_of_life, "first_maintenance": self.first_maintenance,
                "next_maintenance": self.next_maintenance, "maintenance_interval": self.maintenance_interval,
                "maintenance_cost": self.maintenance_cost, "creation_date": self.__creation_date,
                "last_update": self.__last_update}

    @classmethod
    def from_dict(cls, data: dict):
        device = cls(data["id"], data["name"], data["responsible_person"], data["end_of_life"],
                     data["first_maintenance"], data["maintenance_interval"], data["maintenance_cost"])
        device.next_maintenance = data["next_maintenance"]
        device.__creation_date = data["creation_date"]
        device.__last_update = data["last_update"]
        return device


class MaintenanceService:

    @staticmethod
    def calculate_next_maintenance(device: Device, today: date):
        """Nächster Wartungstermin oder None, wenn er nach End of Life liegt"""
        # Hat der Administrator einen Termin gesetzt, wird ab diesem weitergerechnet
        start = device.next_maintenance if device.next_maintenance is not None else device.first_maintenance
        if start >= today:
            next_date = start
        else:
            # Termin = start + k * Intervall, gesucht ist das kleinste k mit Termin >= heute
            k = math.ceil((today - start).days / device.maintenance_interval)
            next_date = start + timedelta(days=k * device.maintenance_interval)
        if next_date > device.end_of_life:
            return None
        return next_date

    @staticmethod
    def get_next_maintenances(today: date) -> list:
        result = []
        for device in Device.find_all():
            next_date = MaintenanceService.calculate_next_maintenance(device, today)
            if next_date is not None:
                result.append({"Gerät": device.name, "Nächste Wartung": next_date,
                               "Kosten (€)": device.maintenance_cost})
        result.sort(key=lambda row: row["Nächste Wartung"])
        return result

    @staticmethod
    def get_costs_per_quarter(today: date) -> list:
        # Kosten der nächsten Wartung jedes Geräts nach Quartal zusammenzählen
        costs = defaultdict(float)
        for row in MaintenanceService.get_next_maintenances(today):
            day = row["Nächste Wartung"]
            costs[f"Q{(day.month - 1) // 3 + 1} {day.year}"] += row["Kosten (€)"]
        return [{"Quartal": quarter, "Kosten (€)": cost} for quarter, cost in costs.items()]
