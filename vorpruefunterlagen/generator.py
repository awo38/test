from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from .models import Vorpruefunterlagen

TABELLEN_KOPF = ["Titel", "Dok.-Nr.", "Datum", "Ersteller", "Status", "Bemerkung"]


def _fett(zelle_text, tabelle_zeile):
    for zelle, text in zip(tabelle_zeile.cells, zelle_text):
        zelle.text = str(text)
        for absatz in zelle.paragraphs:
            for run in absatz.runs:
                run.bold = True


def erstelle_dokument(daten: Vorpruefunterlagen) -> Document:
    doc = Document()

    titel = doc.add_heading("Vorprüfunterlagen", level=0)
    titel.alignment = WD_ALIGN_PARAGRAPH.CENTER

    untertitel = doc.add_heading(daten.projekt.name, level=1)
    untertitel.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph(
        "Diese Unterlagen umfassen die Dokumentation von Planung, Herstellung, "
        "Montage, durchgeführten Prüfungen, Inbetriebsetzung, Betrieb, "
        "Stillsetzung und Entsorgung der Anlage und dienen gleichzeitig als "
        "Nachweis der durchgeführten Prüfungen."
    )

    projekt_tabelle = doc.add_table(rows=0, cols=2)
    projekt_tabelle.style = "Light Grid Accent 1"
    projekt_felder = [
        ("Anlagen-Nr.", daten.projekt.anlagen_nr),
        ("Betreiber", daten.projekt.betreiber),
        ("Standort", daten.projekt.standort),
        ("Ersteller", daten.projekt.ersteller),
        ("Datum", daten.projekt.datum),
    ]
    for bezeichnung, wert in projekt_felder:
        zeile = projekt_tabelle.add_row()
        zeile.cells[0].text = bezeichnung
        for absatz in zeile.cells[0].paragraphs:
            for run in absatz.runs:
                run.bold = True
        zeile.cells[1].text = str(wert)

    doc.add_heading("Inhaltsübersicht", level=1)
    for phase in daten.phasen:
        doc.add_paragraph(f"{phase.name} ({len(phase.dokumente)} Dokument(e))", style="List Bullet")

    for phase in daten.phasen:
        doc.add_page_break()
        doc.add_heading(phase.name, level=1)

        if not phase.dokumente:
            doc.add_paragraph("Keine Dokumente erfasst.")
            continue

        tabelle = doc.add_table(rows=1, cols=len(TABELLEN_KOPF))
        tabelle.style = "Light Grid Accent 1"
        _fett(TABELLEN_KOPF, tabelle.rows[0])

        for dokument in phase.dokumente:
            zeile = tabelle.add_row()
            werte = [
                dokument.titel,
                dokument.dok_nr,
                dokument.datum,
                dokument.ersteller,
                dokument.status,
                dokument.bemerkung,
            ]
            for zelle, wert in zip(zeile.cells, werte):
                zelle.text = str(wert)

    doc.add_page_break()
    doc.add_heading("Ergebnis der Vorprüfung", level=1)

    ergebnis_tabelle = doc.add_table(rows=0, cols=2)
    ergebnis_tabelle.style = "Light Grid Accent 1"
    ergebnis_felder = [
        ("Prüfer", daten.pruefung.pruefer),
        ("Datum", daten.pruefung.datum),
        ("Ergebnis", daten.pruefung.ergebnis),
        ("Bemerkungen", daten.pruefung.bemerkungen),
    ]
    for bezeichnung, wert in ergebnis_felder:
        zeile = ergebnis_tabelle.add_row()
        zeile.cells[0].text = bezeichnung
        for absatz in zeile.cells[0].paragraphs:
            for run in absatz.runs:
                run.bold = True
        zeile.cells[1].text = str(wert)

    doc.add_paragraph()
    unterschrift = doc.add_paragraph("\n\n_________________________\nOrt, Datum, Unterschrift Prüfer")
    unterschrift.runs[0].font.size = Pt(11)

    return doc
