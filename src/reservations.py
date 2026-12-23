from collections import deque
from datetime import date, datetime

from serializable import Serializable


class Reservation(Serializable):
    table_name = "reservations"

    def __init__(self, id: int, device_id: int, user_id: str, start_date: date, end_date: date):
        if end_date <= start_date:
            raise ValueError("Das Enddatum muss nach dem Startdatum liegen.")
        super().__init__(id)
        self.device_id = device_id # id des Geräts
        self.user_id = user_id  # id des Nutzers
        self.start_date = start_date  
        self.end_date = end_date
        self.created_at = datetime.now()

    def store_data(self):
        if self.end_date <= self.start_date:
            raise ValueError("Das Enddatum muss nach dem Startdatum liegen.")
        super().store_data()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "device_id": self.device_id,
            "user_id": self.user_id,
            "start_date": self.start_date,
            "end_date": self.end_date,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict):
        reservation = cls(
            data["id"],
            data["device_id"],
            data["user_id"],
            data["start_date"],
            data["end_date"],
        )
        reservation.created_at = data.get("created_at", datetime.now())
        return reservation


class ReservationService:

    @staticmethod
    def overlaps(start1: date, end1: date, start2: date, end2: date) -> bool:
        """Prüft, ob sich zwei halboffene Zeiträume [start, end) überschneiden."""
        return start1 < end2 and start2 < end1

    @staticmethod
    def get_queue(device_id: int) -> deque:
        """Liefert die Warteschlange (FIFO) aller Reservierungen für ein Gerät."""
        reservations = Reservation.find_by_attribute("device_id", device_id)
        reservations.sort(key=lambda r: (r.created_at, r.id))
        return deque(reservations)

    @staticmethod
    def has_conflict(device_id: int, start_date: date, end_date: date, exclude_id: int | None = None) -> bool:
        """Prüft, ob ein neuer Zeitraum mit einer bestehenden Reservierung desselben Geräts kollidiert."""
        for existing in Reservation.find_by_attribute("device_id", device_id):
            if exclude_id is not None and existing.id == exclude_id:
                continue
            if ReservationService.overlaps(start_date, end_date, existing.start_date, existing.end_date):
                return True
        return False

    @staticmethod
    def next_id() -> int:
        existing = Reservation.find_all()
        if not existing:
            return 1
        return max(r.id for r in existing) + 1

    @staticmethod
    def create_reservation(device_id: int, user_id: str, start_date: date, end_date: date) -> Reservation:
        if end_date <= start_date:
            raise ValueError("Das Enddatum muss nach dem Startdatum liegen.")
        if ReservationService.has_conflict(device_id, start_date, end_date):
            raise ValueError("Für diesen Zeitraum liegt bereits eine Reservierung vor.")
        reservation = Reservation(
            ReservationService.next_id(),
            device_id,
            user_id,
            start_date,
            end_date,
        )
        reservation.store_data()
        return reservation