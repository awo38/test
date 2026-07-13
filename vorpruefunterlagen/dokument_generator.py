import io
import os
import zipfile

from docxtpl import DocxTemplate

VORLAGEN_ORDNER = "vorlagen"


def vorlage_vorhanden(vorlage_dateiname: str, vorlagen_ordner: str = VORLAGEN_ORDNER) -> bool:
    return os.path.isfile(os.path.join(vorlagen_ordner, vorlage_dateiname))


def fuelle_vorlage(vorlage_dateiname: str, kontext: dict, vorlagen_ordner: str = VORLAGEN_ORDNER) -> bytes:
    """Füllt eine Word-Vorlage (docxtpl-Platzhalter) mit dem gegebenen Kontext und gibt die Bytes zurück."""
    pfad = os.path.join(vorlagen_ordner, vorlage_dateiname)
    vorlage = DocxTemplate(pfad)
    vorlage.render(kontext)

    puffer = io.BytesIO()
    vorlage.save(puffer)
    return puffer.getvalue()


def baue_kontext(projekt: dict, dokument_zeile: dict, titel: str, phase: str) -> dict:
    return {
        "projekt_name": projekt.get("name", ""),
        "projekt_anlagen_nr": projekt.get("anlagen_nr", ""),
        "projekt_betreiber": projekt.get("betreiber", ""),
        "projekt_standort": projekt.get("standort", ""),
        "projekt_ersteller": projekt.get("ersteller", ""),
        "projekt_datum": projekt.get("datum", ""),
        "titel": titel,
        "phase": phase,
        "dok_nr": dokument_zeile.get("dok_nr", ""),
        "datum": dokument_zeile.get("datum", ""),
        "ersteller": dokument_zeile.get("ersteller", ""),
        "status": dokument_zeile.get("status", ""),
        "bemerkung": dokument_zeile.get("bemerkung", ""),
    }


def baue_zip(dateien: dict[str, bytes]) -> bytes:
    """Bündelt mehrere generierte Dokumente (Dateiname -> Bytes) in ein Zip-Archiv."""
    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for dateiname, inhalt in dateien.items():
            zf.writestr(dateiname, inhalt)
    return puffer.getvalue()
