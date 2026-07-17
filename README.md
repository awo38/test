# Vorprüfunterlagen-Generator (VPU) & Schweißkalkulation Rohrleitungen

Dieses Repository enthält zwei unabhängige Streamlit-Werkzeuge:

1. **Vorprüfunterlagen-Generator (VPU)** – Haupt-App (`app.py`), siehe unten.
2. **Schweißkalkulation Rohrleitungen** – Zeitkalkulation für Rohrleitungs-
   Baugruppen inkl. isometrischer Skizze, siehe
   [Abschnitt weiter unten](#schweißkalkulation-rohrleitungen).

Beide Tools laufen in derselben Streamlit-Multipage-App; nach dem Start ist
die Schweißkalkulation über die Seitenleiste erreichbar.

## Installation

```bash
pip install -r requirements.txt
```

## App starten

```bash
streamlit run app.py
```

Die App öffnet sich im Browser (Standard: http://localhost:8501). Über die
Seitenleiste links kann zwischen "app" (VPU-Generator, Startseite) und
"Schweisskalkulation" gewechselt werden.

## VPU-Generator

Führt durch vier Schritte:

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

---

## Schweißkalkulation Rohrleitungen

Seite `pages/1_Schweisskalkulation.py`. Damit lässt sich für eine
Baugruppe (z. B. eine Rohrleitungstrasse) aus einzelnen Bauteilen
(gerades Rohr, Bogen, T-Stück/Abzweig, Reduzierstück, Flanschverbindung)
die benötigte Montage-/Schweißzeit berechnen und eine schematische
isometrische Skizze der Baugruppe anzeigen.

### Datengrundlage

`data/aufmassfaktoren_rohrleitungsmontage.xlsx` – Linde AG, Werksgruppe
TVT München, "DIN/ANSI – Aufmaßfaktoren für Rohrleitungsmontage,
oberirdisch" (ZCHG 4-82921). Ein Tabellenblatt je Nennweite (DN6–DN1950)
mit Aufmaßfaktoren (Stunden je Einheit) für ca. 30 Positionen (Rohr
verlegen, Rundnaht/Kehlnaht/Segmentnaht/T-Stutzennaht schweißen,
Formstück einpassen, Flanschverbindung, Armatur einbauen, Druckprobe, …),
je nach Position konstant je DN oder abhängig von der Wanddicke.

Die Arbeitsmappe wurde aus gescannten/OCR-erfassten PDF-Originaltabellen
übertragen (siehe Blatt "Hinweise" in der Datei). Bei
geschäftskritischer Verwendung empfiehlt sich ein Abgleich mit den
Original-Scans, insbesondere bei Sonderformteilen (Pos. 3.5–3.9) und bei
Nennweiten > DN1000 (mehrseitige Originaltabellen).

`schweisskalkulation/katalog.py` parst die Arbeitsmappe automatisch beim
Start der App (gecacht); Tabellenblätter, die mehrere Nennweiten
zusammenfassen (z. B. `DN1100_1200_1300_1350`), werden anhand der
DN-Kennzeichnung in der Zeile "Schedule ->" korrekt in einzelne
Nennweiten aufgeteilt.

### Fachliche Annahmen zur Bauteil-Zuordnung

Welche Positionen der Aufmaßfaktoren-Tabelle zu welchem Bauteiltyp
gehören, ist in `schweisskalkulation/kalkulation.py` hinterlegt (Docstring
am Dateianfang) und dort bei Bedarf anpassbar:

| Bauteiltyp | Positionen |
|---|---|
| Gerades Rohr | 1.1 (Verlegen, je Lfm) + 3.1 (1 Rundnaht) |
| Rohrbogen | 2.2 (Einpassen) + 2× 3.1 (Anschlussnähte), optional 3.3 (Segmentnähte) |
| T-Stück / Abzweig | 2.3 (Einpassen) + 2× 3.1 (Hauptlauf) + 3.4 (Stutzennaht je Abzweig) |
| Reduzierstück | 2.2 (Einpassen, großes Ende) + je 1× 3.1 an beiden Enden |
| Flanschverbindung | 4.1/4.2/4.3 je Druckstufe, bei Demontage × 0.7 (Pos. 4.8) |

Der Werkstoffmultiplikator (Pos. 3.10) ist als editierbares Feld je
Bauteil verfügbar und wirkt nur auf die Schweißnaht-Positionen (3.1–3.8).

### Isometrische Skizze

Keine CAD-Zeichnung, sondern eine schematische Lageskizze
(`schweisskalkulation/isometrie.py`, matplotlib): Jedes Bauteil wird als
Streckenabschnitt in einer von 6 wählbaren Raumrichtungen
(Ost/West/Nord/Süd/Oben/Unten) gezeichnet, in Reihenfolge der Baugruppe
aneinandergereiht und isometrisch projiziert. Verbindungsstellen werden
als Schweißnaht (rotes Kreuz) bzw. Flanschverbindung (schwarzes Quadrat)
markiert, jedes Bauteil ist mit Typ, DN und relevanten Kennwerten
beschriftet.

### Tests

```bash
python3 -m pytest tests/test_schweisskalkulation.py
```

## Tests (alle)

```bash
python3 -m pytest tests/
```
