import os
import sys
import unittest
from datetime import date

# damit die Module aus src gefunden werden
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))

from database_connector import DatabaseConnector
from devices import Device, MaintenanceService
from reservations import Reservation, ReservationService


class TestDatabaseConnector(unittest.TestCase):

    def test_singleton(self):
        self.assertIs(DatabaseConnector(), DatabaseConnector())


class TestReservationConflict(unittest.TestCase):
    # bestehende Reservierung vom 10.01. bis 15.01. (15.01. ist wieder frei)
    start = date(2027, 1, 10)
    end = date(2027, 1, 15)

    def test_1_davor(self):
        self.assertFalse(ReservationService.overlaps(date(2027, 1, 5), date(2027, 1, 10), self.start, self.end))

    def test_2_danach(self):
        self.assertFalse(ReservationService.overlaps(date(2027, 1, 15), date(2027, 1, 20), self.start, self.end))

    def test_3_ueberschneidet_anfang(self):
        self.assertTrue(ReservationService.overlaps(date(2027, 1, 8), date(2027, 1, 12), self.start, self.end))

    def test_4_ueberschneidet_ende(self):
        self.assertTrue(ReservationService.overlaps(date(2027, 1, 12), date(2027, 1, 18), self.start, self.end))

    def test_5_umschliesst(self):
        self.assertTrue(ReservationService.overlaps(date(2027, 1, 5), date(2027, 1, 20), self.start, self.end))

    def test_ende_vor_start(self):
        with self.assertRaises(ValueError):
            Reservation(1, 1001, "test@mci.edu", date(2027, 1, 15), date(2027, 1, 10))


class TestNextMaintenance(unittest.TestCase):

    def setUp(self):
        # erste Wartung 01.01.2027, alle 30 Tage, End of Life Ende 2027
        self.device = Device(1, "Testgerät", "test@mci.edu", date(2027, 12, 31), date(2027, 1, 1), 30, 100.0)

    def test_erste_wartung_in_zukunft(self):
        self.assertEqual(MaintenanceService.calculate_next_maintenance(self.device, date(2026, 12, 1)), date(2027, 1, 1))

    def test_naechster_termin(self):
        self.assertEqual(MaintenanceService.calculate_next_maintenance(self.device, date(2027, 1, 2)), date(2027, 1, 31))

    def test_nach_end_of_life(self):
        self.assertIsNone(MaintenanceService.calculate_next_maintenance(self.device, date(2028, 1, 1)))

    def test_manuell_verschoben(self):
        self.device.next_maintenance = date(2027, 3, 10)
        self.assertEqual(MaintenanceService.calculate_next_maintenance(self.device, date(2027, 3, 11)), date(2027, 4, 9))

    def test_intervall_null(self):
        self.device.maintenance_interval = 0
        with self.assertRaises(ValueError):
            self.device.store_data()


if __name__ == "__main__":
    unittest.main()
