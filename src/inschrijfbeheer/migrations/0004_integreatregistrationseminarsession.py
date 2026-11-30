import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Integreat_RegistrationSeminarSession uit INIS, enkel voor de aanwezigheid.

    Het model is unmanaged: deze migratie raakt de databank niet.
    """

    dependencies = [
        ("inschrijfbeheer", "0003_deelnemer_id_255"),
    ]

    operations = [
        migrations.CreateModel(
            name="IntegreatRegistrationSeminarSession",
            fields=[
                (
                    "oid",
                    models.BigIntegerField(db_column="OID", primary_key=True, serialize=False),
                ),
                (
                    "attended",
                    models.BooleanField(blank=True, db_column="Attended", null=True),
                ),
                (
                    "registration",
                    models.ForeignKey(
                        blank=True,
                        db_column="Registration",
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        to="inschrijfbeheer.integreatregistration",
                    ),
                ),
            ],
            options={
                "db_table": "Integreat_RegistrationSeminarSession",
                "managed": False,
            },
        ),
    ]
