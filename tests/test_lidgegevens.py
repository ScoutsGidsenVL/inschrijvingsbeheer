"""Tests voor de afgeleide velden van LidGegevens."""

from inschrijfbeheer.utils.soap import Groep, LidGegevens


def test_eerste_groep_zonder_groepen():
    assert LidGegevens().eerste_groep == ""


def test_eerste_groep_kiest_alfanumeriek_eerste():
    lid = LidGegevens(
        groepen=[
            Groep(groepsnummer="X1027G"),
            Groep(groepsnummer="O2205G"),
            Groep(groepsnummer="A3101M"),
        ]
    )
    assert lid.eerste_groep == "A3101M"


def test_eerste_groep_negeert_leeg_groepsnummer():
    lid = LidGegevens(groepen=[Groep(groepsnummer=""), Groep(groepsnummer="X1027G")])
    assert lid.eerste_groep == "X1027G"
