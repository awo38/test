# Vorprüfunterlagen-Generator (VPU)

Interaktive Web-App zur Erstellung von Vorprüfunterlagen: TLA(s) auswählen,
benötigte Dokumente per Checkliste bestätigen, Daten einpflegen (manuell
oder per Excel-Import) und daraus die passenden, hinterlegten Word-Vorlagen
automatisch ausfüllen.

## Installation

```bash
pip install -r requirements.txt
```

## App starten

```bash
streamlit run app.py
```

Die App öffnet sich im Browser (Standard: http://localhost:8501) und führt
durch vier Schritte:

1. **TLA auswählen** – Mehrfachauswahl der relevanten TLA(s).
2. **Benötigte Dokumente** – Checkliste aller Dokumenttypen, gruppiert nach
   Lebenszyklus-Phase (Planung, Herstellung, Montage, Prüfungen,
   Inbetriebsetzung, Betrieb, Stillsetzung, Entsorgung). Je nach gewählter
   TLA sind die zugehörigen Dokumente vorausgewählt (bei mehreren TLAs die
   Vereinigungsmenge); die Auswahl lässt sich manuell anpassen.
3. **VPU-Daten einpflegen** – Projektdaten und Dokumentangaben (Dok.-Nr.,
   Datum, Ersteller, Status, Bemerkung) direkt im Formular bearbeiten, oder
   per Excel-Import (`.xlsx`) vorbefüllen.
4. **Word-Dokumente erzeugen** – Für jedes ausgewählte Dokument wird die
   hinterlegte Word-Vorlage automatisch ausgefüllt; alle erzeugten
   Dokumente können gebündelt als ZIP heruntergeladen werden.

## Konfiguration anpassen (echte TLAs/Dokumente/Vorlagen)

Die mitgelieferten Inhalte sind **Platzhalter-Beispiele** und müssen durch
die echten Firmendaten ersetzt werden – ohne Codeänderung:

- `config/dokumente_katalog.yaml` – Katalog aller Dokumenttypen (Phase,
  Anzeigename, zugehörige Word-Vorlage in `vorlagen/`).
- `config/tla_katalog.yaml` – Zuordnung TLA → vorausgewählte Dokument-IDs.
- `vorlagen/*.docx` – die eigentlichen Word-Vorlagen. Platzhalter im
  [docxtpl](https://docxtpl.readthedocs.io/)-Format (`{{ platzhalter }}`),
  verfügbare Felder: `projekt_name`, `projekt_anlagen_nr`,
  `projekt_betreiber`, `projekt_standort`, `projekt_ersteller`,
  `projekt_datum`, `titel`, `phase`, `dok_nr`, `datum`, `ersteller`,
  `status`, `bemerkung`. Der Dateiname muss mit dem `vorlage`-Eintrag im
  Dokumentenkatalog übereinstimmen. Fehlt eine Vorlage, wird das
  betreffende Dokument beim Generieren übersprungen (mit Warnhinweis).

Mit `scripts/erstelle_beispiel_vorlagen.py` lassen sich die
Platzhalter-Vorlagen aus dem aktuellen Dokumentenkatalog neu erzeugen –
nützlich als Ausgangspunkt, um das Platzhalterformat in den echten
Vorlagen zu übernehmen.

## Excel-Import-Format

Die Import-Datei benötigt zwei Tabellenblätter (siehe
`beispiele/beispiel_import.xlsx`):

- **Projekt** – Spalten `Feld`, `Wert`; Zeilen: `name`, `anlagen_nr`,
  `betreiber`, `standort`, `ersteller`, `datum`.
- **Dokumente** – Spalten `dokument_id` (ID aus `dokumente_katalog.yaml`),
  `dok_nr`, `datum`, `ersteller`, `status`, `bemerkung`.

## Alternative: einfaches CLI-Skript (Übersichtsdokument aus YAML)

Für ein einzelnes zusammenfassendes Übersichtsdokument (alle Phasen in
einer Datei, ohne TLA-Auswahl/Vorlagen) steht weiterhin das ursprüngliche
CLI-Skript zur Verfügung:

```bash
python3 -m vorpruefunterlagen.cli beispiele/beispiel_projekt.yaml -o Vorpruefunterlagen.docx
```

Aufbau der YAML-Datei siehe `beispiele/beispiel_projekt.yaml`.

## Tests

```bash
python3 -m pytest tests/
```
