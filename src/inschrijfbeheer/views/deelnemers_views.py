"""
Module die de views bevat voor alle deelnemer gerelateerde zaken.
De views in deze module worden gebruikt voor het pad `/deelnemers/*`

## Functies:
    **deelnemers_lijst:** Geeft een view voor het oplijsten van alle deelnemers
    **deelnemers_detail:** Geeft een view voor het tonen van details over een deelnemer
    **deelnemers_inschrijvingen:** View voor inshrijvingen van een deelnemer
"""

from urllib.parse import urlencode

from django.db.models import F, Q
from django.db.models.lookups import IsNull
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from inschrijfbeheer.models import Deelnemer, Inschrijving
from inschrijfbeheer.utils.auth import check_rollen
from inschrijfbeheer.utils.paginering import pagineer
from inschrijfbeheer.utils.soap import haal_lidgegevens

LEDENZOEKER_URL = "https://intranet.scoutsengidsenvlaanderen.be/bin/ledenzoeker_GA/ledenzoeker.asp"
LIDDETAIL_URL = "https://intranet.scoutsengidsenvlaanderen.be/bin/ledenzoeker_GA/liddetail.asp"


@check_rollen
def deelnemers_lijst(request: HttpRequest) -> HttpResponse:
    """View voor het oplijsten van alle deelnemers in de databank.
    Deze view wordt gebruikt voor `/deelnemers/`.

    De pagina laat filtering toe op basis van het id, de naam of het mailadres van de deelnemer.
    Deelnemers met een foutboodschap (niet gevonden in de GA) staan bovenaan,
    daarna volgt de sortering op achternaam en voornaam.

    Args:
        request (HttpRequest): HTTP request voor de pagina

    Returns:
        HttpResponse: HTML document dat de pagina voorstelt
    """
    zoekterm = request.GET.get("q", "")
    deelnemers = Deelnemer.objects.filter(
        Q(id__icontains=zoekterm)
        | Q(voornaam__icontains=zoekterm)
        | Q(achternaam__icontains=zoekterm)
        | Q(mailadres__icontains=zoekterm)
    ).distinct()
    deelnemers = deelnemers.order_by(
        IsNull(F("foutboodschap"), True), "achternaam", "voornaam", "id"
    )

    deelnemers, querystring = pagineer(request, deelnemers)

    return render(
        request,
        "deelnemers/deelnemers_lijst.html",
        {
            "deelnemers": deelnemers,
            "querystring": querystring,
        },
    )


@check_rollen
def deelnemers_detail(request: HttpRequest, id: str) -> HttpResponse:
    """View voor het weergeven van de details van een deelnemer.
    Deze view wordt gebruikt voor `/deelnemers/<str:id>/`

    Args:
        request (HttpRequest): HTTP request voor de pagina
        id (str): id van de deelnemer, wordt bepaald door de URL

    Returns:
        HttpResponse: HTML document dat de pagina voorstelt
    """
    deelnemer = Deelnemer.objects.get(id=id)
    if deelnemer.foutboodschap is not None:
        # Links om de deelnemer manueel terug te vinden: de inschrijvingen in Weez
        # en een zoekopdracht op naam in de ledenzoeker
        inschrijvingen = Inschrijving.objects.filter(lid=deelnemer, is_weez=True).select_related(
            "evenement"
        )
        naam = f"{deelnemer.voornaam}{deelnemer.achternaam}"
        ledenzoeker_url = f"{LEDENZOEKER_URL}?{urlencode({'Naam': naam})}"
        return render(
            request,
            "deelnemers/deelnemers_ongeldig.html",
            {
                "deelnemer": deelnemer,
                "inschrijvingen": inschrijvingen,
                "ledenzoeker_url": ledenzoeker_url,
            },
        )

    try:
        gegevens = haal_lidgegevens(id)
    except Exception:
        gegevens = None

    # Het id van een geldige deelnemer is het lid-id uit de GA, waarmee de ledenzoeker
    # rechtstreeks de detailpagina van het lid opent
    ledenzoeker_url = f"{LIDDETAIL_URL}?{urlencode({'gaid': deelnemer.id})}"
    return render(
        request,
        "deelnemers/deelnemers_detail.html",
        {
            "deelnemer": deelnemer,
            "gegevens": gegevens,
            "ledenzoeker_url": ledenzoeker_url,
        },
    )


@check_rollen
def deelnemers_inschrijvingen(request: HttpRequest, id: str) -> HttpResponse:
    """View die alle inschrijvingen voor een deelnemer oplijst.
    Deze view wordt gebruikt voor /deelnemers/<id>/inschrijvingen.

    De pagina laat filtering toe op basis van:
     - de naam of het id van een evenement
     - de aanwezigheid van de deelnemer

    Args:
        request (HttpRequest): HTTP request voor de pagina
        id (str): id van de deelnemer, wordt bepaald door de URL

    Returns:
        HttpResponse: HTML document dat de pagina voorstelt
    """
    deelnemer = Deelnemer.objects.get(id=id)
    zoekterm = request.GET.get("q", "")
    aanwezig_filter = request.GET.get("aanwezig", "")

    inschrijvingen = Inschrijving.objects.filter(lid=id).select_related("evenement")

    if zoekterm:
        inschrijvingen = inschrijvingen.filter(
            Q(evenement__id__icontains=zoekterm) | Q(evenement__titel__icontains=zoekterm)
        )

    if aanwezig_filter == "1":
        inschrijvingen = inschrijvingen.filter(annulatie__isnull=True)
    elif aanwezig_filter == "0":
        inschrijvingen = inschrijvingen.exclude(annulatie__isnull=True)

    pagina, querystring = pagineer(request, inschrijvingen)

    return render(
        request,
        "deelnemers/deelnemers_inschrijvingen.html",
        {
            "inschrijvingen": pagina,
            "deelnemer": deelnemer,
            "querystring": querystring,
            "pagina": pagina,
        },
    )
