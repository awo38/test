"""Einfache schematische Isometrie-Skizze einer Rohrleitungs-Baugruppe.

Kein CAD-Ersatz, sondern eine grobe Lageskizze: jedes Bauteil wird als
Streckenabschnitt in einer der 6 Raumrichtungen gezeichnet (Kette entlang
der in der Baugruppe hinterlegten Reihenfolge), isometrisch projiziert.
Verbindungsstellen werden als Schweissnaht- bzw. Flansch-Symbol markiert.
"""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from .modelle import Bauteil, Baugruppe

RICHTUNGSVEKTOREN: dict[str, tuple[float, float, float]] = {
    "Ost": (1, 0, 0),
    "West": (-1, 0, 0),
    "Nord": (0, 1, 0),
    "Sued": (0, -1, 0),
    "Oben": (0, 0, 1),
    "Unten": (0, 0, -1),
}

_COS30 = math.cos(math.radians(30))
_SIN30 = math.sin(math.radians(30))
_STUB_LAENGE = 0.6

_STIL_JE_TYP = {
    "gerade_rohr": dict(color="#1f4e79", linewidth=3.5, linestyle="-"),
    "bogen": dict(color="#1f4e79", linewidth=3.5, linestyle="-"),
    "t_stueck": dict(color="#c55a11", linewidth=3.5, linestyle="-"),
    "reduzierstueck": dict(color="#6a3d9a", linewidth=3.5, linestyle="-"),
    "flansch": dict(color="#555555", linewidth=3.5, linestyle="-"),
}


def _projiziere(punkt: tuple[float, float, float]) -> tuple[float, float]:
    x, y, z = punkt
    ix = (x - y) * _COS30
    iy = (x + y) * _SIN30 - z
    return ix, iy


def _segmentlaenge(bauteil: Bauteil) -> float:
    if bauteil.typ == "gerade_rohr":
        return max(bauteil.laenge_m, 0.3)
    return _STUB_LAENGE


def _label(bauteil: Bauteil) -> str:
    name = bauteil.bezeichnung
    if bauteil.typ == "gerade_rohr":
        titel = name or "Rohr"
        return f"{titel}\nDN{bauteil.dn} L={bauteil.laenge_m:g}m"
    if bauteil.typ == "bogen":
        art = "segmentiert" if bauteil.segmentiert else "gezogen"
        titel = name or "Bogen"
        return f"{titel}\nDN{bauteil.dn} {bauteil.winkel_grad:g}° ({art})"
    if bauteil.typ == "t_stueck":
        titel = name or "T-Stueck"
        return f"{titel}\nDN{bauteil.dn}"
    if bauteil.typ == "reduzierstueck":
        titel = name or "Reduzierung"
        return f"{titel}\nDN{bauteil.dn} -> DN{bauteil.dn2}"
    if bauteil.typ == "flansch":
        titel = name or "Flansch"
        return f"{titel}\nDN{bauteil.dn} {bauteil.druckstufe}"
    return name or bauteil.typ


def zeichne_baugruppe(baugruppe: Baugruppe) -> Figure:
    fig, ax = plt.subplots(figsize=(9, 6))

    punkt = (0.0, 0.0, 0.0)
    ax.plot(*_projiziere(punkt), marker="o", color="black", markersize=5, zorder=3)

    for index, bauteil in enumerate(baugruppe.bauteile):
        richtung = RICHTUNGSVEKTOREN.get(bauteil.richtung, (1, 0, 0))
        laenge = _segmentlaenge(bauteil)
        neuer_punkt = (
            punkt[0] + richtung[0] * laenge,
            punkt[1] + richtung[1] * laenge,
            punkt[2] + richtung[2] * laenge,
        )

        p0 = _projiziere(punkt)
        p1 = _projiziere(neuer_punkt)
        stil = _STIL_JE_TYP.get(bauteil.typ, dict(color="black", linewidth=2, linestyle="-"))
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], solid_capstyle="round", zorder=2, **stil)

        if index > 0:
            if bauteil.typ == "flansch":
                ax.plot(*p0, marker="s", color="black", markersize=7, zorder=3)
            else:
                ax.plot(*p0, marker="x", color="#c00000", markersize=7, markeredgewidth=2, zorder=3)

        mitte = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        ax.annotate(
            _label(bauteil),
            xy=mitte,
            xytext=(8, 8),
            textcoords="offset points",
            fontsize=8,
            ha="left",
            va="bottom",
        )

        punkt = neuer_punkt

    ax.plot(*_projiziere(punkt), marker="o", color="black", markersize=5, zorder=3)

    legende = [
        plt.Line2D([0], [0], marker="x", color="#c00000", linestyle="", markeredgewidth=2, label="Schweissnaht"),
        plt.Line2D([0], [0], marker="s", color="black", linestyle="", label="Flanschverbindung"),
    ]
    ax.legend(handles=legende, loc="upper left", fontsize=8, frameon=False)

    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(baugruppe.name)
    fig.tight_layout()
    return fig
