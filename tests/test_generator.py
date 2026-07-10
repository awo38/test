from vorpruefunterlagen.generator import erstelle_dokument
from vorpruefunterlagen.loader import lade_daten


def test_erstelle_dokument_aus_beispiel(tmp_path):
    daten = lade_daten("beispiele/beispiel_projekt.yaml")
    dokument = erstelle_dokument(daten)

    ausgabe = tmp_path / "test.docx"
    dokument.save(ausgabe)

    assert ausgabe.exists()
    assert dokument.paragraphs[0].text == "Vorprüfunterlagen"
    assert dokument.paragraphs[1].text == daten.projekt.name


def test_phase_ohne_dokumente_wird_vermerkt():
    daten = lade_daten("beispiele/beispiel_projekt.yaml")
    dokument = erstelle_dokument(daten)

    texte = [p.text for p in dokument.paragraphs]
    assert "Keine Dokumente erfasst." in texte
