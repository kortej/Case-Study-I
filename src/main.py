from datetime import date, timedelta

import streamlit as st

from devices import Device, MaintenanceService
from reservations import Reservation, ReservationService
from users import User

st.set_page_config(page_title="Geräte-Verwaltung", page_icon="🛠️", layout="wide")


def run_nutzer():
    st.header("👤 Nutzer-Verwaltung")
    tab_liste, tab_neu = st.tabs(["Alle Nutzer", "Nutzer anlegen"])

    users = User.find_all()
    with tab_liste:
        if users:
            rows = [{"E-Mail (ID)": u.id, "Name": u.name} for u in users]
            st.dataframe(rows, hide_index=True, width="stretch")
        else:
            st.info("Noch keine Nutzer vorhanden.")

    with tab_neu:
        with st.form("form_nutzer_neu"):
            email = st.text_input("E-Mail-Adresse (eindeutige ID)", placeholder="vorname.nachname@mci.edu")
            name = st.text_input("Name", placeholder="Vorname Nachname")
            submitted = st.form_submit_button("Nutzer anlegen")
            if submitted:
                email_clean = email.strip()
                name_clean = name.strip()
                if not email_clean or not name_clean:
                    st.error("Bitte E-Mail-Adresse und Name eingeben.")
                elif User.find_by_id(email_clean) is not None:
                    st.error("Ein Nutzer mit dieser E-Mail-Adresse existiert bereits.")
                else:
                    User(email_clean, name_clean).store_data()
                    st.success(f"Nutzer '{name_clean}' wurde angelegt.")
                    st.rerun()


def run_geraete():
    st.header("🔧 Geräte-Verwaltung")
    tab_liste, tab_bearbeiten = st.tabs(["Alle Geräte", "Gerät anlegen / ändern"])

    devices = Device.find_all()
    users = User.find_all()
    nutzer_ids = [u.id for u in users]

    with tab_liste:
        if devices:
            today = date.today()
            rows = []
            for d in devices:
                next_m = MaintenanceService.calculate_next_maintenance(d, today)
                rows.append({
                    "Inventar-Nr.": d.id,
                    "Name": d.name,
                    "Verantwortlich": d.responsible_person,
                    "End of Life": d.end_of_life,
                    "Nächste Wartung": next_m,
                    "Intervall (Tage)": d.maintenance_interval,
                    "Kosten/Wartung (€)": d.maintenance_cost,
                })
            st.dataframe(rows, hide_index=True, width="stretch")
        else:
            st.info("Noch keine Geräte vorhanden.")

    with tab_bearbeiten:
        if not nutzer_ids:
            st.warning("Bitte lege zuerst mindestens einen Nutzer an.")
            return

        optionen = ["➕ Neues Gerät"] + [f"{d.id} – {d.name}" for d in devices]
        auswahl = st.selectbox("Gerät auswählen", optionen)
        geraet = None
        if auswahl != "➕ Neues Gerät":
            selected_id = int(auswahl.split(" – ")[0])
            geraet = Device.find_by_id(selected_id)

        default_id = max((d.id for d in devices), default=1000) + 1
        default_user_idx = (
            nutzer_ids.index(geraet.responsible_person)
            if geraet and geraet.responsible_person in nutzer_ids
            else 0
        )

        with st.form("form_geraet"):
            col1, col2 = st.columns(2)
            with col1:
                dev_id = st.number_input(
                    "Inventar-Nr. (ID)",
                    min_value=1,
                    step=1,
                    value=geraet.id if geraet else default_id,
                    disabled=geraet is not None,
                )
                dev_name = st.text_input("Gerätename", value=geraet.name if geraet else "")
                responsible = st.selectbox("Verantwortliche Person", nutzer_ids, index=default_user_idx)
                eol = st.date_input("End of Life", value=geraet.end_of_life if geraet else date(2030, 12, 31))
            with col2:
                first_m = st.date_input("Erste Wartung", value=geraet.first_maintenance if geraet else date.today())
                interval = st.number_input(
                    "Wartungsintervall (Tage)",
                    min_value=1,
                    step=1,
                    value=geraet.maintenance_interval if geraet else 90,
                )
                cost = st.number_input(
                    "Kosten pro Wartung (€)",
                    min_value=0.0,
                    step=10.0,
                    value=float(geraet.maintenance_cost) if geraet else 0.0,
                )
                manual_next = st.date_input(
                    "Nächste Wartung manuell setzen (optional)",
                    value=geraet.next_maintenance if geraet else None,
                )

            submitted = st.form_submit_button("Gerät speichern")
            if submitted:
                if not dev_name.strip():
                    st.error("Bitte einen Gerätenamen eingeben.")
                else:
                    try:
                        if geraet is None:
                            new_dev = Device(
                                int(dev_id),
                                dev_name.strip(),
                                responsible,
                                eol,
                                first_m,
                                int(interval),
                                float(cost),
                            )
                            new_dev.next_maintenance = manual_next
                            new_dev.store_data()
                            st.success(f"Gerät '{new_dev.name}' wurde angelegt.")
                        else:
                            geraet.name = dev_name.strip()
                            geraet.responsible_person = responsible
                            geraet.end_of_life = eol
                            geraet.first_maintenance = first_m
                            geraet.maintenance_interval = int(interval)
                            geraet.maintenance_cost = float(cost)
                            geraet.next_maintenance = manual_next
                            geraet.store_data()
                            st.success(f"Gerät '{geraet.name}' wurde aktualisiert.")
                        st.rerun()
                    except ValueError as err:
                        st.error(str(err))


def run_reservierungen():
    st.header("📅 Reservierungen")
    devices = Device.find_all()
    users = User.find_all()

    if not devices:
        st.info("Noch keine Geräte vorhanden.")
        return
    if not users:
        st.info("Noch keine Nutzer vorhanden.")
        return

    geraete_map = {f"{d.id} – {d.name}": d.id for d in devices}
    nutzer_ids = [u.id for u in users]

    gewaehlt_label = st.selectbox("Gerät auswählen", list(geraete_map.keys()))
    device_id = geraete_map[gewaehlt_label]

    col_queue, col_form = st.columns([3, 2])
    with col_queue:
        st.subheader("Warteschlange (first come, first served)")
        queue = ReservationService.get_queue(device_id)
        if queue:
            rows = [
                {
                    "ID": r.id,
                    "Nutzer": r.user_id,
                    "Start": r.start_date,
                    "Ende": r.end_date,
                }
                for r in queue
            ]
            st.dataframe(rows, hide_index=True, width="stretch")

            delete_id = st.selectbox("Reservierung löschen (ID)", [r.id for r in queue])
            if st.button("Ausgewählte Reservierung löschen"):
                res = Reservation.find_by_id(delete_id)
                if res is not None:
                    res.delete()
                    st.success(f"Reservierung #{delete_id} wurde gelöscht.")
                    st.rerun()
        else:
            st.info("Keine Reservierungen für dieses Gerät.")

    with col_form:
        st.subheader("Neue Reservierung")
        with st.form("form_reservierung"):
            user_id = st.selectbox("Nutzer", nutzer_ids)
            today = date.today()
            date_range = st.date_input(
                "Zeitraum (Start bis Ende)",
                value=(today, today + timedelta(days=2)),
            )
            submitted = st.form_submit_button("Reservieren")
            if submitted:
                if not isinstance(date_range, tuple) or len(date_range) != 2:
                    st.error("Bitte Start- undEnddatum auswählen.")
                else:
                    start_date, end_date = date_range
                    try:
                        ReservationService.create_reservation(device_id, user_id, start_date, end_date)
                        st.success("Reservierung gespeichert.")
                        st.rerun()
                    except ValueError as err:
                        st.error(str(err))


def run_wartung():
    st.header("🛠️ Wartungs-Management")
    today = date.today()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Nächste Wartungstermine")
        termine = MaintenanceService.get_next_maintenances(today)
        if termine:
            st.dataframe(termine, hide_index=True, width="stretch")
        else:
            st.info("Keine anstehenden Wartungen.")

    with col2:
        st.subheader("Wartungskosten pro Quartal")
        kosten = MaintenanceService.get_costs_per_quarter(today)
        if kosten:
            st.dataframe(kosten, hide_index=True, width="stretch")
            st.bar_chart(kosten, x="Quartal", y="Kosten (€)", sort=False)
        else:
            st.info("Keine Wartungskosten zu berechnen.")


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
