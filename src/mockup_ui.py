from datetime import date

import streamlit as st

st.set_page_config(page_title="Geräte-Verwaltung", page_icon="🛠️", layout="wide")


# Nutzer, Geräte, Reservierungen, Wartungskosten

def init_mock_data():
    if "nutzer" not in st.session_state:
        st.session_state.nutzer = [
            {"E-Mail (ID)": "max.mustermann@mci.edu", "Name": "Max Mustermann"},
            {"E-Mail (ID)": "erika.mustermann@mci.edu", "Name": "Erika Mustermann"},
            {"E-Mail (ID)": "test.testung@mci.edu", "Name": "Test Testung"},
        ]
    if "geraete" not in st.session_state:
        st.session_state.geraete = [
            {"Inventar-Nr.": 1001, "Name": "Laser-Cutter", "Verantwortlich": "erika.mustermann@mci.edu",
             "Nächste Wartung": date(2027, 1, 15), "Intervall (Tage)": 90, "Kosten/Wartung (€)": 250.0},
            {"Inventar-Nr.": 1002, "Name": "3D-Drucker Prusa", "Verantwortlich": "max.mustermann@mci.edu",
             "Nächste Wartung": date(2026, 12, 20), "Intervall (Tage)": 60, "Kosten/Wartung (€)": 80.0},
            {"Inventar-Nr.": 1003, "Name": "CNC-Fräse", "Verantwortlich": "test.testung@mci.edu",
             "Nächste Wartung": date(2027, 2, 1), "Intervall (Tage)": 180, "Kosten/Wartung (€)": 600.0},
        ]
    if "reservierungen" not in st.session_state:
        st.session_state.reservierungen = [
            {"Gerät": "Laser-Cutter", "Nutzer": "test.testung@mci.edu",
             "Start": date(2026, 12, 10), "Ende": date(2026, 12, 12)},
            {"Gerät": "Laser-Cutter", "Nutzer": "max.mustermann@mci.edu",
             "Start": date(2026, 12, 14), "Ende": date(2026, 12, 15)},
        ]
    if "wartungskosten" not in st.session_state:
        st.session_state.wartungskosten = [
            {"Quartal": "Q4 2026", "Kosten (€)": 80.0},
            {"Quartal": "Q1 2027", "Kosten (€)": 850.0},
            {"Quartal": "Q2 2027", "Kosten (€)": 330.0},
        ]




#Seitenfunktionen

def run_nutzer():
    st.header("👤 Nutzer-Verwaltung")
    tab_liste, tab_neu = st.tabs(["Alle Nutzer", "Nutzer anlegen"])

    with tab_liste:
        st.dataframe(st.session_state.nutzer, hide_index=True, width="stretch")

    with tab_neu:
        with st.form("form_nutzer_neu"):
            st.text_input("E-Mail-Adresse (eindeutige ID)", placeholder="vorname.nachname@mci.edu")
            st.text_input("Name", placeholder="Vorname Nachname")
            st.form_submit_button("Nutzer anlegen")


def run_geraete():
    st.header("🔧 Geräte-Verwaltung")
    tab_liste, tab_bearbeiten = st.tabs(["Alle Geräte", "Gerät anlegen / ändern"])
    nutzer_ids = [n["E-Mail (ID)"] for n in st.session_state.nutzer]

    with tab_liste:
        st.dataframe(st.session_state.geraete, hide_index=True, width="stretch")

    with tab_bearbeiten:
        optionen = ["➕ Neues Gerät"] + [g["Name"] for g in st.session_state.geraete]
        auswahl = st.selectbox("Gerät auswählen", optionen)
        geraet = next((g for g in st.session_state.geraete if g["Name"] == auswahl), None)

        with st.form("form_geraet"):
            col1, col2 = st.columns(2)
            with col1:
                st.number_input("Inventar-Nr. (ID)", min_value=1, step=1,
                                value=geraet["Inventar-Nr."] if geraet else 1004,
                                disabled=geraet is not None)
                st.text_input("Gerätename", value=geraet["Name"] if geraet else "")
                st.selectbox("Verantwortliche Person", nutzer_ids,
                             index=nutzer_ids.index(geraet["Verantwortlich"]) if geraet else 0)
                st.date_input("End of Life", value=date(2030, 12, 31))
            with col2:
                st.date_input("Erste Wartung", value=date(2026, 12, 1))
                st.number_input("Wartungsintervall (Tage)", min_value=1,
                                value=geraet["Intervall (Tage)"] if geraet else 90)
                st.number_input("Kosten pro Wartung (€)", min_value=0.0, step=10.0,
                                value=geraet["Kosten/Wartung (€)"] if geraet else 0.0)
            st.form_submit_button("Gerät speichern")


def run_reservierungen():
    st.header("📅 Reservierungen")
    st.caption("Wird in Case Study II implementiert – hier nur die geplante Struktur.")
    geraete_namen = [g["Name"] for g in st.session_state.geraete]
    nutzer_ids = [n["E-Mail (ID)"] for n in st.session_state.nutzer]

    gewaehlt = st.selectbox("Gerät auswählen", geraete_namen)
    col_queue, col_form = st.columns([3, 2])
    with col_queue:
        st.subheader("Warteschlange (first come, first served)")
        queue = [r for r in st.session_state.reservierungen if r["Gerät"] == gewaehlt]
        if queue:
            st.dataframe(queue, hide_index=True, width="stretch")
        else:
            st.info("Keine Reservierungen für dieses Gerät.")
    with col_form:
        st.subheader("Neue Reservierung")
        with st.form("form_reservierung"):
            st.selectbox("Nutzer", nutzer_ids)
            st.date_input("Zeitraum", value=(date(2026, 12, 16), date(2026, 12, 18)))
            st.form_submit_button("Reservieren")


def run_wartung():
    st.header("🛠️ Wartungs-Management")
    st.caption("Wird in Case Study II implementiert – hier nur die geplante Struktur.")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Nächste Wartungstermine")
        termine = sorted(
            ({"Gerät": g["Name"], "Datum": g["Nächste Wartung"], "Kosten (€)": g["Kosten/Wartung (€)"]}
             for g in st.session_state.geraete),
            key=lambda t: t["Datum"],
        )
        st.dataframe(termine, hide_index=True, width="stretch")
    with col2:
        st.subheader("Wartungskosten pro Quartal")
        st.dataframe(st.session_state.wartungskosten, hide_index=True, width="stretch")
        st.bar_chart(st.session_state.wartungskosten, x="Quartal", y="Kosten (€)", sort=False)



init_mock_data()

SEITEN = {
    "Geräte": run_geraete,
    "Nutzer": run_nutzer,
    "Reservierungen": run_reservierungen,
    "Wartung": run_wartung,
}

with st.sidebar:
    st.title("🛠️ Geräte-Verwaltung")
    st.caption("Angemeldet als **Administrator**")
    seite = st.radio("Navigation", list(SEITEN.keys()), key="seite")

SEITEN[seite]()