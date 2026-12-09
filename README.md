# Case Study I 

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

## Verwendung

- UI-Mockup starten:
  ```bash
  python -m streamlit run src/mockup_ui.py
  ```
- Anwendung starten: -> `src/main.py` ist der Einstiegspunkt der späteren Anwendung und wird in Case Study II ausgebaut.
  ```bash
  python -m streamlit run src/main.py
  ```
- Die Oberfläche öffnet sich unter http://localhost:8501
- Änderungen im Code werden nach dem Speichern übernommen, ein Neustart ist nicht nötig.

## Projektstruktur

```
src/
  main.py          # Einstiegspunkt der Anwendung
  mockup_ui.py     # UI-Mockup (Abgabe I)
  ui_device.py     # UI: Geräte-Verwaltung
  devices.py       # Business Logic: Klasse Device
  users.py         # Business Logic: Klasse User
  queries.py       # Datenbankabfragen
  database.json    # TinyDB-Datenbank
docs/              # Screenshots
requirements.txt   # Abhängigkeiten
```

## UI-Mockup

Das Mockup bildet die Use Cases Nutzer-Verwaltung, Geräte-Verwaltung, Reservierungs-System und
Wartungs-Management ab. Navigiert wird über die Sidebar. Alle Daten sind Platzhalter im
`st.session_state`, Business Logic und Datenbank sind noch nicht angebunden.

**Geräte-Verwaltung – Gerät anlegen / ändern**

![Mockup Geräte-Verwaltung](docs/mockup_geraet_form.png)

**Geräte-Übersicht**

![Mockup Geräte-Übersicht](docs/mockup_geraete.png)

**Wartungs-Management**

![Mockup Wartungs-Management](docs/mockup_wartung.png)