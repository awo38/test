import argparse
import sys

from .generator import erstelle_dokument
from .loader import lade_daten


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Erstellt Vorprüfunterlagen (Word-Dokument) aus einer YAML-Datei."
    )
    parser.add_argument("eingabe", help="Pfad zur YAML-Datei mit Projekt- und Dokumentendaten")
    parser.add_argument(
        "-o", "--ausgabe", default="Vorpruefunterlagen.docx", help="Pfad der zu erzeugenden .docx-Datei"
    )
    args = parser.parse_args(argv)

    daten = lade_daten(args.eingabe)
    dokument = erstelle_dokument(daten)
    dokument.save(args.ausgabe)
    print(f"Vorprüfunterlagen erstellt: {args.ausgabe}")


if __name__ == "__main__":
    sys.exit(main())
