from streamlit.testing.v1 import AppTest


def test_tla_auswahl_selektiert_dokumente_vor():
    at = AppTest.from_file("app.py")
    at.run(timeout=30)

    at.multiselect[0].select("TLA 1 – Beispiel A").run(timeout=30)
    assert not at.exception

    checkbox_werte = {cb.label: cb.value for cb in at.checkbox}
    assert checkbox_werte["2.1 – Datenblatt"] is True
    assert checkbox_werte["4.1 – Werkstoffprüfplan"] is True
    assert checkbox_werte["6.2 – Beschichtungs-, Reinigungs- und Konservierungsplan"] is False


def test_excel_import_und_generierung():
    at = AppTest.from_file("app.py")
    at.run(timeout=30)

    at.multiselect[0].select("TLA 1 – Beispiel A").run(timeout=30)

    with open("beispiele/beispiel_import.xlsx", "rb") as f:
        inhalt = f.read()

    at.file_uploader[0].set_value(
        [("beispiel_import.xlsx", inhalt, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")]
    ).run(timeout=30)
    assert not at.exception

    projektname_feld = next(ti for ti in at.text_input if ti.key == "projekt_projektname")
    assert projektname_feld.value == "Erneuerung Caissonwanddurchführung"

    at.button[0].click().run(timeout=30)
    assert not at.exception
    assert any("Dokument(e) erzeugt" in s.value for s in at.success)
