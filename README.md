# Case Study II - Geräte Verwaltung

**Team:** Julius Korte, Jan Horsthemke

Webanwendung zur Verwaltung von Nutzern, Geräten
(z. B. Laser-Cutter, 3D-Drucker), Reservierungen und Wartungen.
Umgesetzt mit Python, `streamlit` (UI) und `tinydb` (Datenbank) in einer 3-Schichten-Architektur:
User-Interface → Business Logic → Datenbank.

## Installation und Setup

1. Repository klonen
   ```bash
   git clone https://github.com/kortej/Case-Study-I
   cd Case-Study-I
   ```
2. Virtuelle Umgebung erstellen und aktivieren
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```
3. Abhängigkeiten installieren
   ```bash
   pip install -r requirements.txt
   ```

## Architektur

1. **User-Interface (`src/main.py`):** Streamlit-Oberfläche für Geräte, Nutzer, Reservierungen und Wartung.
2. **Business Logic (`src/serializable.py`, `src/users.py`, `src/devices.py`, `src/reservations.py`):** Fachklassen, Validierung, Konfliktprüfung, FIFO-Warteschlange, Berechnung von Wartungsterminen und Wartungskosten.
3. **Datenbank (`src/database_connector.py`, `src/database.json`):** `DatabaseConnector` als Singleton mit TinyDB und Datums-/Zeit-Serialisierung (`TinyDate`, `TinyDateTime`).

## UML-Klassendiagramm

![UML-Klassendiagramm](docs/uml_klassendiagramm.png)

## Verwendung

- Anwendung starten:
  ```bash
  python -m streamlit run src/main.py
  ```
- UI-Mockup starten (Stand Case Study I):
  ```bash
  python -m streamlit run src/mockup_ui.py
  ```
- Unit-Tests ausführen:
  ```bash
  python -m unittest tests/test_case_study.py
  ```
- Die Oberfläche öffnet sich unter http://localhost:8501
- Änderungen im Code werden nach dem Speichern übernommen, ein Neustart ist nicht nötig.

## Projektstruktur

```text
src/
  main.py                # Einstiegspunkt & UI (Streamlit)
  database_connector.py  # Singleton-Verbindung zu TinyDB inkl. Serializer
  serializable.py        # Abstrakte Basisklasse Serializable
  devices.py             # Business Logic: Device, MaintenanceService
  users.py               # Business Logic: User
  reservations.py        # Business Logic: Reservation, ReservationService
  database.json          # TinyDB-Datenbank
  mockup_ui.py           # UI-Mockup (Abgabe I)
tests/
  test_case_study.py     # Unit-Tests
docs/                    # UML-Klassendiagramm & Screenshots
requirements.txt         # Abhängigkeiten
```

## UI-Mockup *(Abgabe I)*

Das Mockup bildet die Use Cases Nutzer-Verwaltung, Geräte-Verwaltung, Reservierungs-System und
Wartungs-Management ab. Navigiert wird über die Sidebar. Alle Daten sind Platzhalter im
`st.session_state`, Business Logic und Datenbank sind noch nicht angebunden.

**Geräte-Verwaltung – Gerät anlegen / ändern**

![Mockup Geräte-Verwaltung](docs/mockup_geraet_form.png)

**Geräte-Übersicht**

![Mockup Geräte-Übersicht](docs/mockup_geraete.png)

**Wartungs-Management**

![Mockup Wartungs-Management](docs/mockup_wartung.png)