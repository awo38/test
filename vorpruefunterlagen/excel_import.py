import pandas as pd

PROJEKT_FELDER = [
    "projekt",
    "sachbegriff",
    "ua",
    "projektname",
    "vorgang",
    "spezifikation",
    "kpl_lfd_nr",
    "einstufung",
    "anlagenteil",
    "anlage",
    "anlagenkennzeichnung",
    "auftragnehmer_hersteller",
    "fabrik_auftrags_bestell_nr",
    "name",
    "datum",
    "kuerzel",
]
DOKUMENT_SPALTEN = ["dokument_id", "ident_nr", "bemerkung"]


def importiere_excel(datei) -> tuple[dict, pd.DataFrame]:
    """Liest eine VPU-Excel-Datei ein.

    Erwartet zwei Tabellenblätter:
      - "Projekt": Spalten "Feld", "Wert" (Zeilen: siehe PROJEKT_FELDER)
      - "Dokumente": Spalten dokument_id, ident_nr, bemerkung

    Gibt (projekt_dict, dokumente_dataframe) zurück.
    """
    blaetter = pd.read_excel(datei, sheet_name=None, dtype=str)

    if "Projekt" not in blaetter or "Dokumente" not in blaetter:
        raise ValueError(
            "Excel-Datei muss die Tabellenblätter 'Projekt' und 'Dokumente' enthalten."
        )

    projekt_df = blaetter["Projekt"].fillna("")
    projekt = {
        str(row["Feld"]).strip(): str(row["Wert"]).strip()
        for _, row in projekt_df.iterrows()
        if str(row["Feld"]).strip() in PROJEKT_FELDER
    }

    dokumente_df = blaetter["Dokumente"].fillna("")
    dokumente_df["dokument_id"] = dokumente_df["dokument_id"].astype(str)
    fehlende_spalten = set(DOKUMENT_SPALTEN) - set(dokumente_df.columns)
    if fehlende_spalten:
        raise ValueError(f"Tabellenblatt 'Dokumente' fehlt Spalten: {sorted(fehlende_spalten)}")

    return projekt, dokumente_df[DOKUMENT_SPALTEN]
