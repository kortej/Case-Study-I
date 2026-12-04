import streamlit as st

st.set_page_config(page_title="Geräte-Verwaltung", page_icon="🛠️", layout="wide")

# Beispieldaten (Mock)
if "nutzer" not in st.session_state:
    st.session_state.nutzer = [
        {"ID": 1, "Name": "test", "E-Mail": "test@mci.edu", "Rolle": "Student"},
    ]

# Sidebar
with st.sidebar:
    st.title("🛠️ Geräte-Verwaltung")
    st.caption("Angemeldet als **Administrator**")
    seite = st.radio("Navigation", ["Geräte", "Nutzer", "Reservierungen", "Wartung"])

# Seiten
if seite == "Nutzer":
    st.header("Nutzer-Verwaltung")
    st.dataframe(st.session_state.nutzer, hide_index=True, width="stretch")
    st.button("Nutzer hinzufügen")

else:
    st.header(seite)
    st.info("Dieser Bereich folgt später.")