"""Berechnung der Montage-/Schweisszeiten je Bauteil und Baugruppe.

Die Zuordnung "Bauteiltyp -> relevante Positionen der Aufmassfaktoren-Tabelle"
basiert auf der ueblichen Praxis der Rohrleitungsmontage-Kalkulation nach
diesem Linde-Schema (siehe data/aufmassfaktoren_rohrleitungsmontage.xlsx,
Blatt "Hinweise"):

- Gerades Rohr:      Pos 1.1 (Verlegen, je Lfm) + Pos 3.1 (Rundnaht je Naht)
- Rohrbogen:         Pos 2.2 (Einpassen) + 2x Pos 3.1 (Anschlussnaehte) und,
                      falls segmentiert, zusaetzlich Pos 3.3 (Segmentnaehte)
- T-Stueck/Abzweig:   Pos 2.3 (Einpassen) + 2x Pos 3.1 (Hauptlauf-Naehte) +
                      Pos 3.4 (Stutzennaht je Abzweig)
- Reduzierstueck:     Pos 2.2 (Einpassen, bezogen auf die groessere Nennweite)
                      + je 1x Pos 3.1 an grossem und kleinem Ende
- Flanschverbindung:  Pos 4.1/4.2/4.3 je nach Druckstufe; bei Demontage wird
                      gemaess Pos 4.8 ("Demontage: 0.7 x Faktoren Pos 4.1-4.4")
                      der Faktor mit 0.7 multipliziert.

Diese Zuordnung ist eine fachliche Annahme und laesst sich bei Bedarf hier
anpassen.
"""

from __future__ import annotations

from dataclasses import dataclass

from .katalog import NennweitenDaten, PositionEintrag
from .modelle import DRUCKSTUFEN, Bauteil, Baugruppe

#: Positionen, auf die der Werkstoffmultiplikator (Pos. 3.10) angewendet wird.
WERKSTOFFMULTIPLIKATOR_POSITIONEN = {"3.1", "3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8"}


@dataclass
class ZeitZeile:
    bauteil_id: str
    bauteil_bezeichnung: str
    pos: str
    beschreibung: str
    bezug: str  # z.B. "DN50 / 3.2mm"
    menge: float
    einheit: str
    faktor_h: float | None
    zeit_h: float
    hinweis: str = ""


def _nennweite(katalog: dict[str, NennweitenDaten], dn: str) -> NennweitenDaten | None:
    return katalog.get(dn)


def _zeile(
    bauteil: Bauteil,
    pos: str,
    nw: NennweitenDaten | None,
    wandstaerke: float | None,
    menge: float,
    einheit: str,
    demontage_faktor: float = 1.0,
) -> ZeitZeile:
    eintrag: PositionEintrag | None = nw.position(pos) if nw else None
    beschreibung = eintrag.bezeichnung if eintrag else pos
    bezug = f"{nw.label}" if nw else bauteil.dn or "?"
    if wandstaerke is not None:
        bezug += f" / {wandstaerke} mm"

    if nw is None:
        return ZeitZeile(
            bauteil.id, bauteil.bezeichnung or bauteil.typ_name, pos, beschreibung,
            bezug, menge, einheit, None, 0.0, hinweis=f"Nennweite '{bauteil.dn}' nicht im Katalog gefunden.",
        )
    if eintrag is None:
        return ZeitZeile(
            bauteil.id, bauteil.bezeichnung or bauteil.typ_name, pos, pos,
            bezug, menge, einheit, None, 0.0, hinweis=f"Position {pos} in {nw.label} nicht vorhanden.",
        )

    faktor = eintrag.wert(wandstaerke)
    if faktor is None:
        hinweis = "Kein Aufmassfaktor fuer diese Wanddicke hinterlegt."
        if eintrag.wandstaerken:
            hinweis += f" Verfuegbar: {', '.join(str(w) for w in eintrag.wandstaerken)} mm."
        return ZeitZeile(
            bauteil.id, bauteil.bezeichnung or bauteil.typ_name, pos, beschreibung,
            bezug, menge, einheit, None, 0.0, hinweis=hinweis,
        )

    effektiver_faktor = faktor * demontage_faktor
    if pos in WERKSTOFFMULTIPLIKATOR_POSITIONEN:
        effektiver_faktor *= bauteil.werkstoffmultiplikator

    hinweis = "Demontage (0.7x)" if demontage_faktor != 1.0 else ""
    return ZeitZeile(
        bauteil.id, bauteil.bezeichnung or bauteil.typ_name, pos, beschreibung,
        bezug, menge, einheit, effektiver_faktor, effektiver_faktor * menge, hinweis=hinweis,
    )


def berechne_bauteil(bauteil: Bauteil, katalog: dict[str, NennweitenDaten]) -> list[ZeitZeile]:
    nw = _nennweite(katalog, bauteil.dn)
    zeilen: list[ZeitZeile] = []

    if bauteil.typ == "gerade_rohr":
        zeilen.append(_zeile(bauteil, "1.1", nw, bauteil.wandstaerke, bauteil.laenge_m * bauteil.menge, "m"))
        zeilen.append(_zeile(bauteil, "3.1", nw, bauteil.wandstaerke, 1 * bauteil.menge, "Naht"))

    elif bauteil.typ == "bogen":
        zeilen.append(_zeile(bauteil, "2.2", nw, None, bauteil.menge, "Stk"))
        zeilen.append(_zeile(bauteil, "3.1", nw, bauteil.wandstaerke, 2 * bauteil.menge, "Naht"))
        if bauteil.segmentiert:
            zeilen.append(
                _zeile(bauteil, "3.3", nw, bauteil.wandstaerke, bauteil.anzahl_segmentnaehte * bauteil.menge, "Naht")
            )

    elif bauteil.typ == "t_stueck":
        zeilen.append(_zeile(bauteil, "2.3", nw, None, bauteil.menge, "Stk"))
        zeilen.append(_zeile(bauteil, "3.1", nw, bauteil.wandstaerke, 2 * bauteil.menge, "Naht"))
        zeilen.append(
            _zeile(bauteil, "3.4", nw, bauteil.wandstaerke, bauteil.anzahl_stutzennaehte * bauteil.menge, "Naht")
        )

    elif bauteil.typ == "reduzierstueck":
        zeilen.append(_zeile(bauteil, "2.2", nw, None, bauteil.menge, "Stk"))
        zeilen.append(_zeile(bauteil, "3.1", nw, bauteil.wandstaerke, 1 * bauteil.menge, "Naht"))
        nw2 = _nennweite(katalog, bauteil.dn2)
        zeile2 = _zeile(bauteil, "3.1", nw2, bauteil.wandstaerke2, 1 * bauteil.menge, "Naht")
        zeile2.bezug += " (kleines Ende)"
        zeilen.append(zeile2)

    elif bauteil.typ == "flansch":
        pos = DRUCKSTUFEN.get(bauteil.druckstufe, "4.1")
        faktor_demontage = 0.7 if bauteil.demontage else 1.0
        zeilen.append(_zeile(bauteil, pos, nw, None, bauteil.menge, "Stk", demontage_faktor=faktor_demontage))

    return zeilen


def berechne_baugruppe(baugruppe: Baugruppe, katalog: dict[str, NennweitenDaten]) -> list[ZeitZeile]:
    zeilen: list[ZeitZeile] = []
    for bauteil in baugruppe.bauteile:
        zeilen.extend(berechne_bauteil(bauteil, katalog))
    return zeilen


def gesamtzeit_h(zeilen: list[ZeitZeile]) -> float:
    return sum(z.zeit_h for z in zeilen)
