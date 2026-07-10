# Vorprüfunterlagen-Generator

Erzeugt aus einer YAML-Datei mit Projekt- und Dokumentendaten ein
strukturiertes Word-Dokument (`.docx`) für die Vorprüfunterlagen einer
Anlage. Das Dokument gliedert sich in die Lebenszyklus-Phasen:

Planung, Herstellung, Montage, Prüfungen, Inbetriebsetzung, Betrieb,
Stillsetzung, Entsorgung

und enthält am Ende einen Abschnitt für das Ergebnis der Vorprüfung
(Prüfer, Datum, Ergebnis, Unterschriftsfeld).

## Installation

```bash
pip install -r requirements.txt
```

## Verwendung

1. Eingabedaten in einer YAML-Datei erfassen (siehe
   `beispiele/beispiel_projekt.yaml` als Vorlage).
2. Dokument generieren:

```bash
python3 -m vorpruefunterlagen.cli beispiele/beispiel_projekt.yaml -o Vorpruefunterlagen.docx
```

## Aufbau der YAML-Datei

```yaml
projekt:
  name: "Name der Anlage"
  anlagen_nr: "..."
  betreiber: "..."
  standort: "..."
  ersteller: "..."
  datum: "..."

phasen:
  - name: "Planung"
    dokumente:
      - titel: "..."
        dok_nr: "..."
        datum: "..."
        ersteller: "..."
        status: "..."
        bemerkung: "..."
  # weitere Phasen: Herstellung, Montage, Prüfungen, Inbetriebsetzung,
  # Betrieb, Stillsetzung, Entsorgung

pruefung:
  pruefer: "..."
  datum: "..."
  ergebnis: "..."
  bemerkungen: "..."
```

Phasen ohne Dokumente können mit `dokumente: []` angelegt werden und
erscheinen im Dokument mit dem Hinweis "Keine Dokumente erfasst."

## Tests

```bash
python3 -m pytest tests/
```
