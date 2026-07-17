"""Einlesen der Linde-Aufmassfaktoren-Arbeitsmappe (DIN/ANSI, Rohrleitungsmontage).

Die Arbeitsmappe enthaelt pro Nennweite (DN) ein Tabellenblatt mit Positionen
(Pos. 1.1 - 7.5). Manche Positionen haben einen konstanten Wert je DN
("Wert (konstant)"), andere haengen von der Wanddicke ab (eine Spalte je
Wanddicke). Einzelne Blaetter fassen mehrere reale Nennweiten zusammen
(z.B. "DN1100_1200_1300_1350"); dort steht in der Zeile "Schedule ->" statt
eines Schedule-Namens ein DN-Kuerzel je Spalte, das die Spalte einer der
zusammengefassten Nennweiten zuordnet.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import openpyxl

STANDARD_PFAD = Path(__file__).resolve().parent.parent / "data" / "aufmassfaktoren_rohrleitungsmontage.xlsx"

_DN_MUSTER = re.compile(r"DN\s*(\d+)\s*([a-zA-Z]*)")


@dataclass
class PositionEintrag:
    pos: str
    bezeichnung: str
    konstant: float | None = None
    je_wandstaerke: dict[float, float] = field(default_factory=dict)

    def wert(self, wandstaerke: float | None) -> float | None:
        """Liefert den Aufmassfaktor: konstant falls vorhanden, sonst je Wanddicke."""
        if self.konstant is not None:
            return self.konstant
        if wandstaerke is None:
            return None
        return self.je_wandstaerke.get(wandstaerke)

    @property
    def wandstaerken(self) -> list[float]:
        return sorted(self.je_wandstaerke.keys())


@dataclass
class NennweitenDaten:
    dn: str
    label: str
    aussendurchmesser_mm: float | None
    quelle: str | None
    positionen: dict[str, PositionEintrag] = field(default_factory=dict)

    @property
    def wandstaerken(self) -> list[float]:
        werte: set[float] = set()
        for eintrag in self.positionen.values():
            werte.update(eintrag.je_wandstaerke.keys())
        return sorted(werte)

    def position(self, pos: str) -> PositionEintrag | None:
        return self.positionen.get(pos)


def _parse_float(wert) -> float | None:
    if wert is None:
        return None
    if isinstance(wert, (int, float)):
        return float(wert)
    text = str(wert).strip().replace(",", ".")
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _parse_kopfzeile(text: str | None) -> tuple[str, list[float], str | None]:
    """Extrahiert Nennweiten-Label, Aussendurchmesser-Werte und Quelle aus Zeile 1."""
    if not text:
        return "", [], None
    teile = [t.strip() for t in text.split("|")]
    label = teile[0].replace("Nennweite:", "").strip() if teile else ""
    aussendurchmesser: list[float] = []
    quelle = None
    for teil in teile[1:]:
        if teil.startswith("Aussendurchmesser"):
            aussendurchmesser = [float(z) for z in re.findall(r"[\d]+(?:\.[\d]+)?", teil)]
        elif teil.startswith("Quelle"):
            quelle = teil.split(":", 1)[-1].strip()
    return label, aussendurchmesser, quelle


def _dn_gruppen_je_spalte(schedule_zeile: list, sheet_dn_key: str) -> list[str]:
    """Ordnet jeder Wanddicken-Spalte ihre reale Nennweite zu.

    Normalerweise gehoert jede Spalte zur Nennweite des Blattes. Bei
    zusammengefassten Blaettern steht statt eines Schedule-Namens ein
    DN-Kuerzel (z.B. "DN1200" oder "DN1500=60") in der Zeile "Schedule ->".
    """
    gruppen = []
    for zelle in schedule_zeile:
        treffer = _DN_MUSTER.search(str(zelle)) if zelle else None
        if treffer:
            gruppen.append(treffer.group(1))
        else:
            gruppen.append(sheet_dn_key)
    return gruppen


def _sheet_dn_key(sheet_name: str, label: str) -> str:
    quelle = label or sheet_name
    treffer = _DN_MUSTER.search(quelle)
    if treffer:
        return f"{treffer.group(1)}{treffer.group(2)}"
    # Fallback: Ziffern aus dem Blattnamen
    ziffern = re.findall(r"\d+", sheet_name)
    return ziffern[0] if ziffern else sheet_name


def lade_katalog(pfad: str | Path = STANDARD_PFAD) -> dict[str, NennweitenDaten]:
    """Laedt die Arbeitsmappe und liefert ein Dict dn_key -> NennweitenDaten."""
    workbook = openpyxl.load_workbook(pfad, data_only=True)
    katalog: dict[str, NennweitenDaten] = {}

    for sheet_name in workbook.sheetnames:
        if sheet_name.strip().lower() == "hinweise":
            continue
        ws = workbook[sheet_name]

        kopf_text = ws.cell(row=1, column=1).value
        label, aussendurchmesser_liste, quelle = _parse_kopfzeile(kopf_text)
        sheet_dn_key = _sheet_dn_key(sheet_name, label)

        header_zeile = [ws.cell(row=3, column=c).value for c in range(4, ws.max_column + 1)]
        schedule_zeile = [ws.cell(row=4, column=c).value for c in range(4, ws.max_column + 1)]
        dn_je_spalte = _dn_gruppen_je_spalte(schedule_zeile, sheet_dn_key)
        wandstaerke_je_spalte = [_parse_float(w) for w in header_zeile]

        # Distinct reale Nennweiten dieses Blatts, in Erscheinungsreihenfolge.
        distincte_dns = list(dict.fromkeys(dn_je_spalte)) or [sheet_dn_key]
        mehrfach_blatt = len(distincte_dns) > 1
        aussendurchmesser_je_dn = dict(zip(distincte_dns, aussendurchmesser_liste))
        label_je_dn = {
            dn_key: (f"DN{dn_key}" if mehrfach_blatt else label)
            for dn_key in distincte_dns
        }

        for row in range(6, ws.max_row + 1):
            pos = ws.cell(row=row, column=1).value
            if pos is None:
                continue
            pos = str(pos).strip()
            bezeichnung = str(ws.cell(row=row, column=2).value or "").strip()
            konstant = _parse_float(ws.cell(row=row, column=3).value)

            werte_je_dn: dict[str, dict[float, float]] = {}
            for spalten_index, (dn_key, wandstaerke) in enumerate(zip(dn_je_spalte, wandstaerke_je_spalte)):
                zellwert = _parse_float(ws.cell(row=row, column=4 + spalten_index).value)
                if zellwert is None or wandstaerke is None:
                    continue
                werte_je_dn.setdefault(dn_key, {})[wandstaerke] = zellwert

            for dn_key in distincte_dns:
                if dn_key not in katalog:
                    katalog[dn_key] = NennweitenDaten(
                        dn=dn_key,
                        label=label_je_dn.get(dn_key, f"DN{dn_key}"),
                        aussendurchmesser_mm=aussendurchmesser_je_dn.get(dn_key),
                        quelle=quelle,
                    )
                eintrag = katalog[dn_key].positionen.get(pos)
                if eintrag is None:
                    eintrag = PositionEintrag(pos=pos, bezeichnung=bezeichnung)
                    katalog[dn_key].positionen[pos] = eintrag
                # "Wert (konstant)" gilt fuer das gesamte Blatt; bei
                # zusammengefassten Blaettern nur der ersten (fuehrenden) DN
                # zuordnen, um Mehrfachzuweisung zu vermeiden.
                if konstant is not None and not mehrfach_blatt:
                    eintrag.konstant = konstant
                if dn_key in werte_je_dn:
                    eintrag.je_wandstaerke.update(werte_je_dn[dn_key])

    return katalog


@lru_cache(maxsize=1)
def lade_katalog_cached(pfad: str = str(STANDARD_PFAD)) -> dict[str, NennweitenDaten]:
    return lade_katalog(pfad)


def sortierte_dn_liste(katalog: dict[str, NennweitenDaten]) -> list[str]:
    def schluessel(dn_key: str):
        ziffern = re.match(r"\d+", dn_key)
        zahl = int(ziffern.group()) if ziffern else 0
        return (zahl, dn_key)

    return sorted(katalog.keys(), key=schluessel)
