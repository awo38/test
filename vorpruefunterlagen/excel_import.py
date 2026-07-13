import pandas as pd

PROJEKT_FELDER = ["name", "anlagen_nr", "betreiber", "standort", "ersteller", "datum"]
DOKUMENT_SPALTEN = ["dokument_id", "dok_nr", "datum", "ersteller", "status", "bemerkung"]


def importiere_excel(datei) -> tuple[dict, pd.DataFrame]:
    """Liest eine VPU-Excel-Datei ein.

    Erwartet zwei Tabellenblätter:
      - "Projekt": Spalten "Feld", "Wert" (Zeilen: name, anlagen_nr, betreiber, standort, ersteller, datum)
      - "Dokumente": Spalten dokument_id, dok_nr, datum, ersteller, status, bemerkung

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
    fehlende_spalten = set(DOKUMENT_SPALTEN) - set(dokumente_df.columns)
    if fehlende_spalten:
        raise ValueError(f"Tabellenblatt 'Dokumente' fehlt Spalten: {sorted(fehlende_spalten)}")

    return projekt, dokumente_df[DOKUMENT_SPALTEN]
