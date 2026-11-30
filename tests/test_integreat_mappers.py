"""Unit tests voor de zuivere functies van de Integreat-mappers, zonder databank of netwerk."""

from datetime import datetime

from inschrijfbeheer.mapping.logic.integreat_mappers.inschrijving_mapper import (
    STATUS_GEANNULEERD,
    bepaal_annulatie,
)

BEVESTIGD = 2
DEELNEMER = 81480150
ANNULATIE_KOSTELOOS = 86706950
ANNULATIE_MET_KOST = 86706960

GEANNULEERD_OP = datetime(2026, 3, 3)
AFGEMELD_OP = datetime(2026, 2, 2)
INGESCHREVEN_OP = datetime(2026, 1, 1)


def test_bevestigd_is_niet_geannuleerd():
    # ook een ingevulde CanceledDate maakt een bevestigde inschrijving niet geannuleerd
    assert bepaal_annulatie(BEVESTIGD, DEELNEMER, GEANNULEERD_OP, None, INGESCHREVEN_OP) is None
    assert bepaal_annulatie(None, None, None, None, INGESCHREVEN_OP) is None


def test_status_geannuleerd():
    assert (
        bepaal_annulatie(STATUS_GEANNULEERD, DEELNEMER, GEANNULEERD_OP, AFGEMELD_OP, None)
        == GEANNULEERD_OP
    )


def test_deelnemertype_annulatie():
    for deelnemertype in (ANNULATIE_KOSTELOOS, ANNULATIE_MET_KOST):
        assert (
            bepaal_annulatie(BEVESTIGD, deelnemertype, GEANNULEERD_OP, None, None) == GEANNULEERD_OP
        )


def test_terugval_tijdstip():
    assert (
        bepaal_annulatie(STATUS_GEANNULEERD, DEELNEMER, None, AFGEMELD_OP, INGESCHREVEN_OP)
        == AFGEMELD_OP
    )
    assert (
        bepaal_annulatie(STATUS_GEANNULEERD, DEELNEMER, None, None, INGESCHREVEN_OP)
        == INGESCHREVEN_OP
    )
