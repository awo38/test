"""Erzeugt Beispiel-Word-Vorlagen (mit docxtpl-Platzhaltern) für jeden Eintrag
im Dokumentenkatalog. Dient als Startpunkt/Demonstration des Platzhalter-Formats
– bitte durch die echten Firmenvorlagen ersetzen (gleicher Dateiname in vorlagen/,
gleiche Platzhalternamen wie unten verwendet).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from docx import Document  # noqa: E402

from vorpruefunterlagen.katalog import lade_dokumente_katalog  # noqa: E402

VORLAGEN_ORDNER = "vorlagen"


def erstelle_vorlage(pfad: str, titel: str) -> None:
    doc = Document()
    doc.add_heading(titel, level=0)
    doc.add_paragraph("Projekt: {{ projekt_name }} (Anlagen-Nr. {{ projekt_anlagen_nr }})")
    doc.add_paragraph("Betreiber: {{ projekt_betreiber }}")
    doc.add_paragraph("Standort: {{ projekt_standort }}")
    doc.add_paragraph()
    doc.add_heading("Dokumentangaben", level=1)

    tabelle = doc.add_table(rows=0, cols=2)
    tabelle.style = "Light Grid Accent 1"
    felder = [
        ("Dok.-Nr.", "{{ dok_nr }}"),
        ("Datum", "{{ datum }}"),
        ("Ersteller", "{{ ersteller }}"),
        ("Status", "{{ status }}"),
        ("Bemerkung", "{{ bemerkung }}"),
    ]
    for bezeichnung, platzhalter in felder:
        zeile = tabelle.add_row()
        zeile.cells[0].text = bezeichnung
        zeile.cells[1].text = platzhalter

    doc.add_paragraph()
    doc.add_paragraph("Erstellt von: {{ projekt_ersteller }}   Datum: {{ projekt_datum }}")

    doc.save(pfad)


def main():
    os.makedirs(VORLAGEN_ORDNER, exist_ok=True)
    katalog = lade_dokumente_katalog()
    for eintrag in katalog:
        pfad = os.path.join(VORLAGEN_ORDNER, eintrag.vorlage)
        erstelle_vorlage(pfad, eintrag.titel)
        print(f"erstellt: {pfad}")


if __name__ == "__main__":
    main()
