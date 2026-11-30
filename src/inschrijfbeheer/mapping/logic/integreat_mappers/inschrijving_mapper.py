from dataclasses import dataclass
from datetime import datetime

from inschrijfbeheer.mapping.logic.mapper import Doelgegevens, Mapper
from inschrijfbeheer.models import (
    Deelnemer,
    DeelnemerType,
    Evenement,
    Inschrijving,
    IntegreatRegistration,
)

# oid in Integreat_RegistrationStatus (1 concept, 2 bevestigd, 3 geannuleerd)
STATUS_GEANNULEERD = 3

# oid's in Integreat_ParticipantType die een annulatie aanduiden
DEELNEMERTYPES_ANNULATIE = frozenset(
    {
        86706950,  # Annulatie kosteloos
        86706960,  # Annulatie met administratieve kost
    }
)


def bepaal_annulatie(
    status: int | None,
    deelnemertype: int | None,
    geannuleerd_op: datetime | None,
    afgemeld_op: datetime | None,
    ingeschreven_op: datetime | None,
) -> datetime | None:
    """Tijdstip van annulatie, of None als de inschrijving niet geannuleerd is.

    Een inschrijving is geannuleerd als de status Geannuleerd is of het
    deelnemertype een annulatie aanduidt. CanceledDate is in INIS niet altijd
    ingevuld, daarom vallen we terug op de uitschrijfdatum en daarna op de
    inschrijfdatum.
    """
    if status != STATUS_GEANNULEERD and deelnemertype not in DEELNEMERTYPES_ANNULATIE:
        return None
    return geannuleerd_op or afgemeld_op or ingeschreven_op


@dataclass(frozen=True)
class InschrijvingContext:
    """Alle drie zijn al bewaard voor de inschrijving gemapt wordt."""

    evenement: Evenement
    deelnemer: Deelnemer
    deelnemertype: DeelnemerType


class IntegreatInschrijvingMapper(Mapper[IntegreatRegistration, InschrijvingContext, Inschrijving]):
    """Inschrijving uit een Integreat-registratie.

    Alleen de oid is sleutel. In de oude code stonden evenement en lid er ook
    bij, waardoor een gewijzigd evenement of lid geen bestaande rij meer vond
    en er een tweede rij met dezelfde primaire sleutel aangemaakt werd.
    """

    def map(
        self, bron: IntegreatRegistration, context: InschrijvingContext
    ) -> Doelgegevens[Inschrijving]:
        annulatie = bepaal_annulatie(
            bron.status,
            bron.deelnemers_type_id,
            bron.annulatie,
            bron.afmelding,
            bron.tijdstip,
        )
        return Doelgegevens(
            sleutels={"id": bron.oid},
            velden={
                "evenement": context.evenement,
                "lid": context.deelnemer,
                "deelnemertype": context.deelnemertype,
                "tijdstip": bron.tijdstip,
                "prijs": bron.price,
                "annulatie": annulatie,
                "annulatie_reden": bron.canceledmotivation if annulatie else None,
                # aanwezig wordt door IntegreatRegistrationProvider geannoteerd
                "registratie": bron.aanwezig,
            },
        )
