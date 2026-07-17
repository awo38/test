from schweisskalkulation.kalkulation import berechne_bauteil, berechne_baugruppe, gesamtzeit_h
from schweisskalkulation.katalog import lade_katalog, sortierte_dn_liste
from schweisskalkulation.modelle import Bauteil, Baugruppe


def test_katalog_laedt_alle_nennweiten():
    katalog = lade_katalog()
    dns = sortierte_dn_liste(katalog)
    assert len(dns) >= 40
    assert "50" in dns
    assert dns[0] == "6"


def test_katalog_werte_je_wandstaerke():
    katalog = lade_katalog()
    dn50 = katalog["50"]
    assert dn50.aussendurchmesser_mm == 60.3
    rundnaht = dn50.position("3.1")
    assert rundnaht is not None
    assert rundnaht.wert(3.2) == 0.816
    assert rundnaht.wert(7.1) == 0.946
    assert rundnaht.wert(999) is None


def test_katalog_konstante_werte():
    katalog = lade_katalog()
    dn50 = katalog["50"]
    formstueck = dn50.position("2.2")
    assert formstueck.wert(None) == 0.517
    # Konstante Werte sind unabhaengig von der Wanddicke.
    assert formstueck.wert(3.2) == 0.517


def test_katalog_zusammengefasstes_blatt_wird_aufgeteilt():
    katalog = lade_katalog()
    for dn in ("1100", "1200", "1300", "1350"):
        assert dn in katalog
    dn1200 = katalog["1200"]
    rohr_verlegen = dn1200.position("1.1")
    assert rohr_verlegen.wert(7.1) == 4.058


def test_gerades_rohr_berechnung():
    katalog = lade_katalog()
    bauteil = Bauteil(typ="gerade_rohr", dn="50", wandstaerke=3.2, laenge_m=4.0)
    zeilen = berechne_bauteil(bauteil, katalog)
    positionen = {z.pos: z for z in zeilen}
    assert positionen["1.1"].zeit_h == 4.0 * 0.32
    assert positionen["3.1"].zeit_h == 0.816
    assert all(z.hinweis == "" for z in zeilen)


def test_bogen_mit_segmentnaehten():
    katalog = lade_katalog()
    bauteil = Bauteil(
        typ="bogen", dn="50", wandstaerke=3.2, segmentiert=True, anzahl_segmentnaehte=3
    )
    zeilen = berechne_bauteil(bauteil, katalog)
    positionen = {z.pos: z for z in zeilen}
    assert positionen["2.2"].zeit_h == 0.517
    assert positionen["3.1"].menge == 2
    assert positionen["3.3"].menge == 3


def test_reduzierstueck_beide_enden():
    katalog = lade_katalog()
    bauteil = Bauteil(typ="reduzierstueck", dn="50", wandstaerke=3.2, dn2="25", wandstaerke2=3.4)
    zeilen = berechne_bauteil(bauteil, katalog)
    rundnaehte = [z for z in zeilen if z.pos == "3.1"]
    assert len(rundnaehte) == 2
    assert {z.bezug.split(" / ")[0] for z in rundnaehte} == {"DN50 (2in)", "DN25 (1in)"}


def test_flansch_demontage_faktor():
    katalog = lade_katalog()
    normal = Bauteil(typ="flansch", dn="50", druckstufe="PN10-40")
    demontiert = Bauteil(typ="flansch", dn="50", druckstufe="PN10-40", demontage=True)
    zeit_normal = berechne_bauteil(normal, katalog)[0].zeit_h
    zeit_demontage = berechne_bauteil(demontiert, katalog)[0].zeit_h
    assert zeit_demontage == round(zeit_normal * 0.7, 10)


def test_werkstoffmultiplikator_wirkt_nur_auf_schweissnaehte():
    katalog = lade_katalog()
    bauteil = Bauteil(typ="gerade_rohr", dn="50", wandstaerke=3.2, laenge_m=2.0, werkstoffmultiplikator=1.5)
    zeilen = {z.pos: z for z in berechne_bauteil(bauteil, katalog)}
    # Pos 1.1 (Verlegen) ist keine Schweissnaht -> unveraendert.
    assert zeilen["1.1"].zeit_h == 2.0 * 0.32
    # Pos 3.1 (Rundnaht) bekommt den Multiplikator.
    assert zeilen["3.1"].zeit_h == 0.816 * 1.5


def test_fehlende_wandstaerke_liefert_hinweis_statt_absturz():
    katalog = lade_katalog()
    bauteil = Bauteil(typ="gerade_rohr", dn="50", wandstaerke=0.5, laenge_m=1.0)
    zeilen = {z.pos: z for z in berechne_bauteil(bauteil, katalog)}
    assert zeilen["3.1"].faktor_h is None
    assert zeilen["3.1"].zeit_h == 0.0
    assert "Kein Aufmassfaktor" in zeilen["3.1"].hinweis


def test_baugruppe_gesamtzeit():
    katalog = lade_katalog()
    baugruppe = Baugruppe(
        name="Test",
        bauteile=[
            Bauteil(typ="gerade_rohr", dn="50", wandstaerke=3.2, laenge_m=4.0),
            Bauteil(typ="flansch", dn="50", druckstufe="PN10-40"),
        ],
    )
    zeilen = berechne_baugruppe(baugruppe, katalog)
    erwartet = 4.0 * 0.32 + 0.816 + 0.62
    assert round(gesamtzeit_h(zeilen), 6) == round(erwartet, 6)
