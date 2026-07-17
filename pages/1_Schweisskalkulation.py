import io
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from schweisskalkulation.isometrie import zeichne_baugruppe
from schweisskalkulation.kalkulation import berechne_baugruppe, gesamtzeit_h
from schweisskalkulation.katalog import lade_katalog_cached, sortierte_dn_liste
from schweisskalkulation.modelle import BAUTEILTYPEN, DRUCKSTUFEN, RICHTUNGEN, Bauteil, Baugruppe

st.set_page_config(page_title="Schweisskalkulation Rohrleitungen", layout="wide")
st.title("Kalkulation von Rohrleitungs-Baugruppen")
st.caption(
    "Zeiten je Bauteil auf Basis der Linde-Aufmassfaktoren (DIN/ANSI, Rohrleitungsmontage oberirdisch). "
    "Bauteile hinzufuegen, Zeiten und isometrische Skizze werden automatisch berechnet."
)

katalog = lade_katalog_cached()
dn_liste = sortierte_dn_liste(katalog)


def dn_label(dn: str) -> str:
    return katalog[dn].label


if "baugruppe" not in st.session_state:
    st.session_state.baugruppe = Baugruppe(name="Neue Baugruppe")

baugruppe: Baugruppe = st.session_state.baugruppe

with st.expander("Hinweis zur Datengrundlage"):
    st.markdown(
        "Quelle: `data/aufmassfaktoren_rohrleitungsmontage.xlsx` (Linde AG, ZCHG 4-82921, "
        "aus eingescannten/OCR-erfassten Original-Tabellen uebertragen). Bei geschaeftskritischer "
        "Verwendung Stichproben gegen die Original-Scans pruefen, insbesondere bei Sonderformteilen "
        "und Nennweiten > DN1000.\n\n"
        "**Fachliche Annahme zur Bauteil-Zuordnung** (in `schweisskalkulation/kalkulation.py` anpassbar):\n"
        "- Gerades Rohr: Pos. 1.1 (Verlegen je Lfm) + Pos. 3.1 (1 Rundnaht)\n"
        "- Rohrbogen: Pos. 2.2 (Einpassen) + 2x Pos. 3.1 (Anschlussnaehte), bei Bedarf zusaetzlich Pos. 3.3 (Segmentnaehte)\n"
        "- T-Stueck/Abzweig: Pos. 2.3 (Einpassen) + 2x Pos. 3.1 (Hauptlauf) + Pos. 3.4 (Stutzennaht je Abzweig)\n"
        "- Reduzierstueck: Pos. 2.2 (Einpassen, grosses Ende) + je 1x Pos. 3.1 an beiden Enden\n"
        "- Flanschverbindung: Pos. 4.1/4.2/4.3 je Druckstufe, bei Demontage x 0.7 (Pos. 4.8)"
    )

st.header("1. Baugruppe")
baugruppe.name = st.text_input("Bezeichnung der Baugruppe", value=baugruppe.name)

st.header("2. Bauteil hinzufuegen")

typ_optionen = list(BAUTEILTYPEN.keys())
typ = st.selectbox("Bauteiltyp", options=typ_optionen, format_func=lambda t: BAUTEILTYPEN[t], key="neuer_typ")

spalten = st.columns(4)
with spalten[0]:
    bezeichnung = st.text_input("Bezeichnung (optional)", key="neu_bezeichnung")
with spalten[1]:
    dn = st.selectbox("Nennweite (DN)", options=dn_liste, format_func=dn_label, key="neu_dn")
with spalten[2]:
    wandstaerken = katalog[dn].wandstaerken if dn else []
    wandstaerke = st.selectbox("Wandstaerke (mm)", options=wandstaerken, key="neu_wandstaerke") if wandstaerken else None
with spalten[3]:
    richtung = st.selectbox("Zeichenrichtung (Isometrie)", options=RICHTUNGEN, key="neu_richtung")

dn2 = None
wandstaerke2 = None
laenge_m = 1.0
winkel_grad = 90.0
segmentiert = False
anzahl_segmentnaehte = 2
anzahl_stutzennaehte = 1
druckstufe = "PN10-40"
demontage = False

if typ == "gerade_rohr":
    laenge_m = st.number_input("Rohrlaenge (m)", min_value=0.01, value=1.0, step=0.1, key="neu_laenge")

elif typ == "bogen":
    spalten_b = st.columns(3)
    with spalten_b[0]:
        winkel_grad = st.selectbox("Bogenwinkel (°)", options=[90.0, 45.0, 30.0, 15.0], key="neu_winkel")
    with spalten_b[1]:
        segmentiert = st.checkbox("Segmentiert (gestueckelt)", key="neu_segmentiert")
    with spalten_b[2]:
        anzahl_segmentnaehte = st.number_input(
            "Anzahl Segmentnaehte", min_value=1, value=2, step=1, disabled=not segmentiert, key="neu_seg_naehte"
        )

elif typ == "t_stueck":
    anzahl_stutzennaehte = st.number_input("Anzahl Stutzennaehte (Abzweige)", min_value=1, value=1, step=1, key="neu_stutzen")

elif typ == "reduzierstueck":
    spalten_r = st.columns(2)
    with spalten_r[0]:
        dn2 = st.selectbox("Nennweite kleines Ende (DN)", options=dn_liste, format_func=dn_label, key="neu_dn2")
    with spalten_r[1]:
        wandstaerken2 = katalog[dn2].wandstaerken if dn2 else []
        wandstaerke2 = (
            st.selectbox("Wandstaerke kleines Ende (mm)", options=wandstaerken2, key="neu_wandstaerke2")
            if wandstaerken2
            else None
        )

elif typ == "flansch":
    spalten_f = st.columns(2)
    with spalten_f[0]:
        druckstufe = st.selectbox("Druckstufe", options=list(DRUCKSTUFEN.keys()), key="neu_druckstufe")
    with spalten_f[1]:
        demontage = st.checkbox("Demontage (Faktor x 0.7)", key="neu_demontage")

spalten_g = st.columns(3)
with spalten_g[0]:
    menge = st.number_input("Menge (Anzahl gleicher Bauteile)", min_value=1, value=1, step=1, key="neu_menge")
with spalten_g[1]:
    werkstoffmultiplikator = st.number_input(
        "Werkstoffmultiplikator (Pos. 3.10, z.B. Edelstahl > 1.0)",
        min_value=0.1,
        value=1.0,
        step=0.05,
        key="neu_werkstoff",
    )

if st.button("Bauteil hinzufuegen", type="primary"):
    baugruppe.bauteile.append(
        Bauteil(
            typ=typ,
            bezeichnung=bezeichnung,
            dn=dn,
            wandstaerke=wandstaerke,
            dn2=dn2 or "",
            wandstaerke2=wandstaerke2,
            laenge_m=laenge_m,
            winkel_grad=winkel_grad,
            segmentiert=segmentiert,
            anzahl_segmentnaehte=int(anzahl_segmentnaehte),
            anzahl_stutzennaehte=int(anzahl_stutzennaehte),
            druckstufe=druckstufe,
            demontage=demontage,
            werkstoffmultiplikator=werkstoffmultiplikator,
            richtung=richtung,
            menge=int(menge),
        )
    )
    st.rerun()

st.header("3. Bauteile der Baugruppe")

if not baugruppe.bauteile:
    st.info("Noch keine Bauteile hinzugefuegt.")
else:
    for i, b in enumerate(baugruppe.bauteile):
        spalte_info, spalte_del = st.columns([10, 1])
        with spalte_info:
            details = f"**{i + 1}. {b.bezeichnung or b.typ_name}** — {b.typ_name}, DN{b.dn}"
            if b.wandstaerke:
                details += f", {b.wandstaerke} mm"
            if b.typ == "gerade_rohr":
                details += f", L={b.laenge_m:g} m"
            if b.typ == "reduzierstueck":
                details += f" -> DN{b.dn2} ({b.wandstaerke2} mm)"
            details += f", Menge={b.menge}, Richtung={b.richtung}"
            st.markdown(details)
        with spalte_del:
            if st.button("Entfernen", key=f"del_{b.id}"):
                baugruppe.bauteile.remove(b)
                st.rerun()

    st.divider()
    st.header("4. Ergebnis")

    zeilen = berechne_baugruppe(baugruppe, katalog)
    df = pd.DataFrame(
        [
            {
                "Bauteil": z.bauteil_bezeichnung,
                "Pos.": z.pos,
                "Vorgang": z.beschreibung,
                "Bezug": z.bezug,
                "Menge": z.menge,
                "Einheit": z.einheit,
                "Faktor (h/Einheit)": z.faktor_h,
                "Zeit (h)": round(z.zeit_h, 3),
                "Hinweis": z.hinweis,
            }
            for z in zeilen
        ]
    )
    st.dataframe(df, width="stretch", hide_index=True)

    fehlend = [z for z in zeilen if z.faktor_h is None]
    if fehlend:
        st.warning(
            f"{len(fehlend)} Position(en) ohne hinterlegten Faktor (siehe Spalte 'Hinweis') — "
            "diese sind mit 0h in die Summe eingegangen."
        )

    gesamt = gesamtzeit_h(zeilen)
    stunden_je_tag = st.number_input("Stunden je Arbeitstag (fuer Tage-Anzeige)", min_value=1.0, value=8.0, step=0.5)
    m1, m2 = st.columns(2)
    m1.metric("Gesamtzeit", f"{gesamt:.2f} h")
    m2.metric("entspricht", f"{gesamt / stunden_je_tag:.2f} Arbeitstage(n)")

    puffer = io.BytesIO()
    with pd.ExcelWriter(puffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Kalkulation")
    st.download_button(
        "Ergebnis als Excel herunterladen",
        data=puffer.getvalue(),
        file_name=f"kalkulation_{baugruppe.name.replace(' ', '_')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    st.divider()
    st.header("5. Isometrische Skizze")
    fig = zeichne_baugruppe(baugruppe)
    st.pyplot(fig)

if baugruppe.bauteile and st.button("Baugruppe zuruecksetzen"):
    st.session_state.baugruppe = Baugruppe(name="Neue Baugruppe")
    st.rerun()
