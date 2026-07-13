from dataclasses import dataclass

import yaml

DOKUMENTE_KATALOG_PFAD = "config/dokumente_katalog.yaml"
TLA_KATALOG_PFAD = "config/tla_katalog.yaml"


@dataclass
class Dokumenttyp:
    id: str
    hauptgruppe: str
    titel: str
    vorlage: str
    positionsliste: bool = False


@dataclass
class Tla:
    id: str
    name: str
    dokumente: list[str]


def lade_dokumente_katalog(pfad: str = DOKUMENTE_KATALOG_PFAD) -> list[Dokumenttyp]:
    with open(pfad, encoding="utf-8") as f:
        rohdaten = yaml.safe_load(f) or []
    return [Dokumenttyp(**eintrag) for eintrag in rohdaten]


def lade_tla_katalog(pfad: str = TLA_KATALOG_PFAD) -> list[Tla]:
    with open(pfad, encoding="utf-8") as f:
        rohdaten = yaml.safe_load(f) or []
    return [Tla(**eintrag) for eintrag in rohdaten]


def vorausgewaehlte_dokumente(tla_ids: list[str], tla_katalog: list[Tla]) -> set[str]:
    tla_by_id = {tla.id: tla for tla in tla_katalog}
    ausgewaehlt: set[str] = set()
    for tla_id in tla_ids:
        tla = tla_by_id.get(tla_id)
        if tla:
            ausgewaehlt.update(tla.dokumente)
    return ausgewaehlt
