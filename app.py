import pandas as pd
import streamlit as st

from vorpruefunterlagen.dokument_generator import baue_kontext, baue_zip, fuelle_vorlage, vorlage_vorhanden
from vorpruefunterlagen.excel_import import PROJEKT_FELDER, importiere_excel
from vorpruefunterlagen.katalog import lade_dokumente_katalog, lade_tla_katalog, vorausgewaehlte_dokumente

st.set_page_config(page_title="Vorprüfunterlagen-Generator", layout="wide")
st.title("Vorprüfunterlagen (VPU) – Generator")

dokumente_katalog = lade_dokumente_katalog()
tla_katalog = lade_tla_katalog()
dokument_by_id = {d.id: d for d in dokumente_katalog}

DOKUMENT_SPALTEN = ["dokument_id", "dok_nr", "datum", "ersteller", "status", "bemerkung"]
FELD_LABELS = {
    "name": "Anlagenname",
    "anlagen_nr": "Anlagen-Nr.",
    "betreiber": "Betreiber",
    "standort": "Standort",
    "ersteller": "Ersteller (VPU)",
    "datum": "Datum",
}

# ---------------------------------------------------------------------------
# Schritt 1: TLA auswählen
# ---------------------------------------------------------------------------
st.header("1. TLA auswählen")
tla_optionen = {tla.id: tla.name for tla in tla_katalog}
ausgewaehlte_tla_ids = st.multiselect(
    "Nach welcher/n TLA soll die VPU erstellt werden? (Mehrfachauswahl möglich)",
    options=list(tla_optionen.keys()),
    format_func=lambda tla_id: tla_optionen[tla_id],
)

vorausgewaehlt = vorausgewaehlte_dokumente(ausgewaehlte_tla_ids, tla_katalog)

# Checkbox-Vorauswahl neu setzen, sobald sich die TLA-Auswahl ändert.
if st.session_state.get("_letzte_tla_auswahl") != ausgewaehlte_tla_ids:
    for d in dokumente_katalog:
        st.session_state[f"chk_{d.id}"] = d.id in vorausgewaehlt
    st.session_state["_letzte_tla_auswahl"] = ausgewaehlte_tla_ids

# ---------------------------------------------------------------------------
# Schritt 2: Dokumenten-Checkliste
# ---------------------------------------------------------------------------
st.header("2. Benötigte Dokumente")
st.caption("Je nach gewählter TLA sind Dokumente vorausgewählt. Die Auswahl kann angepasst werden.")

phasen_reihenfolge = []
for d in dokumente_katalog:
    if d.phase not in phasen_reihenfolge:
        phasen_reihenfolge.append(d.phase)

ausgewaehlte_dokumente_ids = []
spalten = st.columns(len(phasen_reihenfolge)) if phasen_reihenfolge else []
for spalte, phase in zip(spalten, phasen_reihenfolge):
    with spalte:
        st.markdown(f"**{phase}**")
        for d in [d for d in dokumente_katalog if d.phase == phase]:
            if st.checkbox(d.titel, key=f"chk_{d.id}"):
                ausgewaehlte_dokumente_ids.append(d.id)

if not ausgewaehlte_dokumente_ids:
    st.info("Bitte mindestens ein Dokument auswählen, um fortzufahren.")
    st.stop()

# ---------------------------------------------------------------------------
# Schritt 3: VPU-Daten einpflegen
# ---------------------------------------------------------------------------
st.header("3. VPU-Daten einpflegen")

if "projekt_daten" not in st.session_state:
    st.session_state.projekt_daten = {feld: "" for feld in PROJEKT_FELDER}
if "dokumente_daten" not in st.session_state:
    st.session_state.dokumente_daten = pd.DataFrame(columns=DOKUMENT_SPALTEN)

with st.expander("Aus Excel importieren"):
    hochgeladene_datei = st.file_uploader(
        "Excel-Datei (.xlsx) mit Tabellenblättern 'Projekt' und 'Dokumente'", type=["xlsx"]
    )
    if hochgeladene_datei is not None:
        try:
            projekt, dokumente_df = importiere_excel(hochgeladene_datei)
            st.session_state.projekt_daten.update(projekt)
            for feld, wert in projekt.items():
                st.session_state[f"projekt_{feld}"] = wert
            st.session_state.dokumente_daten = dokumente_df
            st.success("Import erfolgreich.")
        except ValueError as fehler:
            st.error(str(fehler))

st.subheader("Projektdaten")
projekt_spalten = st.columns(3)
for i, feld in enumerate(PROJEKT_FELDER):
    schluessel = f"projekt_{feld}"
    if schluessel not in st.session_state:
        st.session_state[schluessel] = st.session_state.projekt_daten.get(feld, "")
    with projekt_spalten[i % 3]:
        st.session_state.projekt_daten[feld] = st.text_input(FELD_LABELS[feld], key=schluessel)

st.subheader("Dokumentangaben")

importierte_daten = st.session_state.dokumente_daten
importierte_daten = (
    importierte_daten.set_index("dokument_id") if not importierte_daten.empty else pd.DataFrame()
)

zeilen = []
for dok_id in ausgewaehlte_dokumente_ids:
    if not importierte_daten.empty and dok_id in importierte_daten.index:
        zeile = importierte_daten.loc[dok_id].to_dict()
    else:
        zeile = {"dok_nr": "", "datum": "", "ersteller": "", "status": "", "bemerkung": ""}
    zeile["dokument_id"] = dok_id
    zeile["titel"] = dokument_by_id[dok_id].titel
    zeilen.append(zeile)

bearbeitbare_tabelle = pd.DataFrame(zeilen)[["titel", "dokument_id"] + DOKUMENT_SPALTEN[1:]]
bearbeitet = st.data_editor(
    bearbeitbare_tabelle,
    column_order=["titel", "dok_nr", "datum", "ersteller", "status", "bemerkung"],
    disabled=["titel"],
    hide_index=True,
    width="stretch",
    key="dokumente_editor",
)

# ---------------------------------------------------------------------------
# Schritt 4: Word-Dokumente erzeugen
# ---------------------------------------------------------------------------
st.header("4. Word-Dokumente erzeugen")

if st.button("VPU-Dokumente generieren", type="primary"):
    projekt = st.session_state.projekt_daten
    generierte_dateien = {}
    fehlende_vorlagen = []

    for _, zeile in bearbeitet.iterrows():
        dok = dokument_by_id[zeile["dokument_id"]]
        if not vorlage_vorhanden(dok.vorlage):
            fehlende_vorlagen.append(dok.titel)
            continue
        kontext = baue_kontext(projekt, zeile.to_dict(), dok.titel, dok.phase)
        inhalt = fuelle_vorlage(dok.vorlage, kontext)
        generierte_dateien[f"{dok.id}.docx"] = inhalt

    if fehlende_vorlagen:
        st.warning(f"Keine Vorlage gefunden für: {', '.join(fehlende_vorlagen)} – wurde übersprungen.")

    if generierte_dateien:
        st.success(f"{len(generierte_dateien)} Dokument(e) erzeugt.")
        st.download_button(
            "Alle Dokumente als ZIP herunterladen",
            data=baue_zip(generierte_dateien),
            file_name="vpu_dokumente.zip",
            mime="application/zip",
        )
    else:
        st.error("Keine Dokumente konnten erzeugt werden.")
