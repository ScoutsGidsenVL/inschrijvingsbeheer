"""Lidgegevens en ledenzoekerlinks voor de pagina's die een deelnemer tonen."""

from urllib.parse import urlencode

from inschrijfbeheer.models import Deelnemer
from inschrijfbeheer.utils.soap import haal_lidgegevens

LEDENZOEKER_URL = "https://intranet.scoutsengidsenvlaanderen.be/bin/ledenzoeker_GA/ledenzoeker.asp"
LIDDETAIL_URL = "https://intranet.scoutsengidsenvlaanderen.be/bin/ledenzoeker_GA/liddetail.asp"


def lidgegevens_context(deelnemer: Deelnemer) -> dict:
    """Context voor de template `deelnemers/_lidgegevens.html`.

    Een deelnemer met een foutboodschap staat niet in de GA: die krijgt geen
    lidgegevens en een zoekopdracht op naam in de ledenzoeker. Een geldige deelnemer
    heeft het lid-id uit de GA als id, waarmee de ledenzoeker het lid meteen opent.

    Args:
        deelnemer (Deelnemer): de deelnemer die de pagina toont

    Returns:
        dict: `gegevens` (LidGegevens of None) en `ledenzoeker_url`
    """
    if deelnemer.foutboodschap is not None:
        naam = f"{deelnemer.voornaam}{deelnemer.achternaam}"
        return {
            "gegevens": None,
            "ledenzoeker_url": f"{LEDENZOEKER_URL}?{urlencode({'Naam': naam})}",
        }

    try:
        gegevens = haal_lidgegevens(deelnemer.id)
    except Exception:
        gegevens = None

    return {
        "gegevens": gegevens,
        "ledenzoeker_url": f"{LIDDETAIL_URL}?{urlencode({'gaid': deelnemer.id})}",
    }
