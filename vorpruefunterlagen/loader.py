import yaml

from .models import Dokument, Phase, Projekt, Pruefung, Vorpruefunterlagen


def lade_daten(pfad: str) -> Vorpruefunterlagen:
    with open(pfad, encoding="utf-8") as f:
        rohdaten = yaml.safe_load(f)

    projekt = Projekt(**rohdaten["projekt"])

    phasen = []
    for phase_rohdaten in rohdaten.get("phasen", []):
        dokumente = [Dokument(**d) for d in phase_rohdaten.get("dokumente", [])]
        phasen.append(Phase(name=phase_rohdaten["name"], dokumente=dokumente))

    pruefung = Pruefung(**rohdaten.get("pruefung", {}))

    return Vorpruefunterlagen(projekt=projekt, phasen=phasen, pruefung=pruefung)
