# Vorprüfunterlagen-Generator (VPU)

Interaktive Web-App zur Erstellung von Vorprüfunterlagen: TLA(s) auswählen,
benötigte Unterlagengruppen (UG) per Checkliste bestätigen, VPU-Daten
einpflegen (manuell oder per Excel-Import) und daraus die hinterlegten
Word-Vorlagen automatisch ausfüllen.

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
2. **Benötigte Unterlagengruppen (UG)** – Checkliste aller UGs (0–7 mit
   Untergliederung, entsprechend dem Inhaltsverzeichnis der VPU). Je nach
   gewählter TLA sind die zugehörigen UGs vorausgewählt (bei mehreren TLAs
   die Vereinigungsmenge); die Auswahl lässt sich manuell anpassen. UGs ohne
   hinterlegte Vorlage sind mit "(keine Vorlage)" gekennzeichnet.
3. **VPU-Daten einpflegen** – Projektweite Angaben (Projekt, Sachbegriff, UA,
   Projektname, Vorgang, Spezifikation, Anlage, Anlagenteil, ...) sowie je UG
   die Ident-Nr., direkt im Formular oder per Excel-Import (`.xlsx`).
4. **Word-Dokumente erzeugen** – Für jede ausgewählte UG mit hinterlegter
   Vorlage werden die `[Platzhalter]` durch die eingepflegten Werte ersetzt;
   alle erzeugten Dokumente können gebündelt als ZIP heruntergeladen werden.

## Wichtiger Hinweis zu den mitgelieferten Vorlagen

Die Vorlagen in `vorlagen/` sind reale VPU-Dokumente eines früheren Projekts
(Erneuerung einer Caissonwanddurchführung). Zwei Dinge sind zu beachten:

- **Offene `[Platzhalter]`** (z. B. `[Projekt]`, `[Anlage]`, `[Ident-Nr.]`)
  werden von der App automatisch befüllt.
- **Bereits vorhandene Altdaten aus dem Ursprungsprojekt** (z. B. Datumsangaben,
  Namen, Revisionsstände, technische Fließtexte wie Berechnungsgrundlagen
  oder der Beschichtungsplan-Text) sind **fester Bestandteil der Vorlage** und
  werden von der Platzhalter-Ersetzung **nicht** angefasst. Diese Inhalte
  müssen vor der Wiederverwendung als generische Vorlage manuell bereinigt
  bzw. an das neue Projekt angepasst werden.

Verzeichnis-Dokumente mit mehreren Positionen (Zeichnungsverzeichnis UG 2.2,
Stücklistenverzeichnis UG 2.4, Datenblattverzeichnis UG 6.1) haben je Position
eine eigene Ident-Nr. – diese werden aktuell **nicht** automatisch befüllt
(sonst bekämen alle Positionen denselben Wert) und müssen weiterhin manuell
in Word ausgefüllt werden.

## Konfiguration anpassen (echte TLAs/UGs/Vorlagen)

Ohne Codeänderung anpassbar:

- `config/dokumente_katalog.yaml` – Katalog aller Unterlagengruppen
  (Hauptgruppe, Anzeigename, zugehörige Word-Vorlage in `vorlagen/`,
  `positionsliste: true/false`).
- `config/tla_katalog.yaml` – Zuordnung TLA → vorausgewählte UG-IDs. Enthält
  die 15 TLAs aus Kap. 1.01–1.27. **Aktueller Planungsstand:** alle TLAs
  benötigen dasselbe UG-Set (0.0, 2.1, 2.2, 2.4, 4.1, 5.1, 5.2, 6.1) – falls
  sich das UG-Set künftig pro TLA unterscheiden soll, hier die `dokumente`-Liste
  je TLA anpassen (die YAML-Anker (`&standard_ug_set`/`*standard_ug_set`)
  sorgen aktuell dafür, dass alle TLAs dieselbe Liste referenzieren).
- `vorlagen/*.docx` – die Word-Vorlagen. Platzhalter-Format: `[Feldname]`
  irgendwo im Fließtext oder in Tabellenzellen. Verfügbare Felder: `Projekt`,
  `Sachbegriff`, `UA`, `Projektname`, `Vorgang`, `Spezifikation`,
  `KPL-lfd. Nr.`, `Einstufung`, `Anlagenteil`, `Anlage`,
  `Anlagenkennzeichnung`, `Auftragnehmer / Hersteller`,
  `Fabrik-/Auftrags-/Bestell-Nr.`, `Name`, `Datum`, `Kürzel` sowie
  `Ident-Nr.` (nur bei UGs ohne Positionsliste). Der Dateiname muss mit dem
  `vorlage`-Eintrag im Dokumentenkatalog übereinstimmen. Fehlt eine Vorlage,
  wird die UG beim Generieren übersprungen (mit Warnhinweis).

## Excel-Import-Format

Die Import-Datei benötigt zwei Tabellenblätter (siehe
`beispiele/beispiel_import.xlsx`):

- **Projekt** – Spalten `Feld`, `Wert`; Zeilen: `projekt`, `sachbegriff`,
  `ua`, `projektname`, `vorgang`, `spezifikation`, `kpl_lfd_nr`,
  `einstufung`, `anlagenteil`, `anlage`, `anlagenkennzeichnung`,
  `auftragnehmer_hersteller`, `fabrik_auftrags_bestell_nr`, `name`, `datum`,
  `kuerzel`.
- **Dokumente** – Spalten `dokument_id` (UG-Nr. aus
  `dokumente_katalog.yaml`, z. B. `2.1`), `ident_nr`, `bemerkung`.

## Alternative: einfaches CLI-Skript (Übersichtsdokument aus YAML)

Für ein einzelnes zusammenfassendes Lebenszyklus-Übersichtsdokument (ohne
UG-Systematik/Vorlagen, alle Phasen in einer Datei) steht weiterhin das
ursprüngliche CLI-Skript zur Verfügung:

```bash
python3 -m vorpruefunterlagen.cli beispiele/beispiel_projekt.yaml -o Vorpruefunterlagen.docx
```

Aufbau der YAML-Datei siehe `beispiele/beispiel_projekt.yaml`.

## Tests

```bash
python3 -m pytest tests/
```
