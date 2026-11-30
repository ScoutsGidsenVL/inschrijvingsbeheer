from django.db.models import BooleanField, Case, Exists, OuterRef, QuerySet, Value, When

from inschrijfbeheer.mapping.providers.data_provider import EvenementFilter
from inschrijfbeheer.models import IntegreatRegistration, IntegreatRegistrationSeminarSession

from .integreat_provider import IntegreatProvider


class IntegreatRegistrationProvider(IntegreatProvider[IntegreatRegistration]):
    model = IntegreatRegistration
    identifier_veld = "oid"

    selecteer_relaties = ("seminar",)

    def basis_queryset(self) -> QuerySet[IntegreatRegistration]:
        """Voegt `aanwezig` toe: waar als de deelnemer op minstens één sessie aanwezig was.

        INIS houdt de aanwezigheid per sessie bij in Integreat_RegistrationSeminarSession.
        SQL Server aanvaardt geen kale EXISTS in de SELECT, daarom de CASE WHEN.
        """
        sessies = IntegreatRegistrationSeminarSession.objects.filter(
            registration=OuterRef("oid"), attended=True
        )
        aanwezig = Case(
            When(Exists(sessies), then=Value(True)),
            default=Value(False),
            output_field=BooleanField(),
        )
        return super().basis_queryset().annotate(aanwezig=aanwezig)

    def pas_filter_toe(
        self,
        queryset: QuerySet[IntegreatRegistration],
        filter: EvenementFilter,
    ) -> QuerySet[IntegreatRegistration]:
        if filter.sync_alles or filter.evenement_id is None:
            return queryset

        queryset = queryset.filter(seminar__code=filter.evenement_id)
        return queryset
