"""Datenmodelle fuer Bauteile und Baugruppen der Schweisskalkulation."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field

#: Isometrische Zeichenrichtungen, siehe isometrie.py fuer die Vektor-Zuordnung.
RICHTUNGEN = ["Ost", "West", "Nord", "Sued", "Oben", "Unten"]

DRUCKSTUFEN = {
    "PN10-40": "4.1",
    "PN64-160": "4.2",
    "PN250-320": "4.3",
}

BAUTEILTYPEN = {
    "gerade_rohr": "Gerades Rohr (Rundnaht)",
    "bogen": "Rohrbogen",
    "t_stueck": "T-Stueck / Abzweig",
    "reduzierstueck": "Reduzierstueck",
    "flansch": "Flanschverbindung",
}


@dataclass
class Bauteil:
    typ: str
    bezeichnung: str = ""
    dn: str = ""
    wandstaerke: float | None = None
    dn2: str = ""
    wandstaerke2: float | None = None
    laenge_m: float = 1.0
    winkel_grad: float = 90.0
    segmentiert: bool = False
    anzahl_segmentnaehte: int = 2
    anzahl_stutzennaehte: int = 1
    druckstufe: str = "PN10-40"
    demontage: bool = False
    werkstoffmultiplikator: float = 1.0
    richtung: str = "Ost"
    menge: int = 1
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])

    @property
    def typ_name(self) -> str:
        return BAUTEILTYPEN.get(self.typ, self.typ)


@dataclass
class Baugruppe:
    name: str = "Neue Baugruppe"
    bauteile: list[Bauteil] = field(default_factory=list)
