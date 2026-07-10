from dataclasses import dataclass, field

STANDARD_PHASEN = [
    "Planung",
    "Herstellung",
    "Montage",
    "Prüfungen",
    "Inbetriebsetzung",
    "Betrieb",
    "Stillsetzung",
    "Entsorgung",
]


@dataclass
class Dokument:
    titel: str
    dok_nr: str = ""
    datum: str = ""
    ersteller: str = ""
    status: str = ""
    bemerkung: str = ""


@dataclass
class Phase:
    name: str
    dokumente: list[Dokument] = field(default_factory=list)


@dataclass
class Projekt:
    name: str
    anlagen_nr: str = ""
    betreiber: str = ""
    standort: str = ""
    ersteller: str = ""
    datum: str = ""


@dataclass
class Pruefung:
    pruefer: str = ""
    datum: str = ""
    ergebnis: str = ""
    bemerkungen: str = ""


@dataclass
class Vorpruefunterlagen:
    projekt: Projekt
    phasen: list[Phase]
    pruefung: Pruefung
