import io
import os
import zipfile

from docx import Document
from docx.oxml.ns import qn

VORLAGEN_ORDNER = "vorlagen"

# Zuordnung: interner Feldschlüssel -> Platzhalter-Bezeichnung in den Vorlagen (Text in [ ]).
PROJEKT_PLATZHALTER = {
    "projekt": "Projekt",
    "sachbegriff": "Sachbegriff",
    "ua": "UA",
    "projektname": "Projektname",
    "vorgang": "Vorgang",
    "spezifikation": "Spezifikation",
    "kpl_lfd_nr": "KPL-lfd. Nr.",
    "einstufung": "Einstufung",
    "anlagenteil": "Anlagenteil",
    "anlage": "Anlage",
    "anlagenkennzeichnung": "Anlagenkennzeichnung",
    "auftragnehmer_hersteller": "Auftragnehmer / Hersteller",
    "fabrik_auftrags_bestell_nr": "Fabrik-/Auftrags-/Bestell-Nr.",
    "name": "Name",
    "datum": "Datum",
    "kuerzel": "Kürzel",
}
IDENT_NR_PLATZHALTER = "Ident-Nr."


def vorlage_vorhanden(vorlage_dateiname: str, vorlagen_ordner: str = VORLAGEN_ORDNER) -> bool:
    return bool(vorlage_dateiname) and os.path.isfile(os.path.join(vorlagen_ordner, vorlage_dateiname))


def _wp_elemente(xml_element):
    """Liefert alle w:p-Elemente unterhalb von xml_element (rekursiv, auch aus
    Tabellen, Content-Controls (w:sdt) etc.). Arbeitet direkt auf der XML-Ebene
    (statt über die python-docx Table/Row/Cell-API), da diese bei unregelmäßig
    verschmolzenen Tabellenzellen (wie in UG_0, UG_5.1/5.2) einen bekannten
    Fehler wirft."""
    return xml_element.iter(qn("w:p"))


def _ersetze_in_wp(p_element, werte: dict) -> None:
    text_elemente = list(p_element.iter(qn("w:t")))
    text = "".join(element.text or "" for element in text_elemente)
    if "[" not in text:
        return

    neuer_text = text
    for feld, wert in werte.items():
        neuer_text = neuer_text.replace(f"[{feld}]", str(wert))

    if neuer_text == text or not text_elemente:
        return

    text_elemente[0].text = neuer_text
    for element in text_elemente[1:]:
        element.text = ""


def fuelle_vorlage(vorlage_dateiname: str, werte: dict, vorlagen_ordner: str = VORLAGEN_ORDNER) -> bytes:
    """Ersetzt [Platzhalter]-Tokens in der Word-Vorlage durch die übergebenen Werte
    (überall im Dokumenttext, in Tabellen sowie in Kopf-/Fußzeilen) und gibt die
    Bytes des ausgefüllten Dokuments zurück."""
    pfad = os.path.join(vorlagen_ordner, vorlage_dateiname)
    doc = Document(pfad)

    wurzel_elemente = [doc.element.body]
    for section in doc.sections:
        wurzel_elemente.append(section.header._element)
        wurzel_elemente.append(section.footer._element)

    for wurzel in wurzel_elemente:
        for p_element in _wp_elemente(wurzel):
            _ersetze_in_wp(p_element, werte)

    puffer = io.BytesIO()
    doc.save(puffer)
    return puffer.getvalue()


def baue_werte(projekt: dict, ident_nr: str, positionsliste: bool) -> dict:
    werte = {platzhalter: projekt.get(feld, "") for feld, platzhalter in PROJEKT_PLATZHALTER.items()}
    if not positionsliste:
        werte[IDENT_NR_PLATZHALTER] = ident_nr
    return werte


def baue_zip(dateien: dict[str, bytes]) -> bytes:
    """Bündelt mehrere generierte Dokumente (Dateiname -> Bytes) in ein Zip-Archiv."""
    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for dateiname, inhalt in dateien.items():
            zf.writestr(dateiname, inhalt)
    return puffer.getvalue()
