from django.db import migrations, models


class Migration(migrations.Migration):
    """Deelnemer krijgt het alfanumeriek eerste groepsnummer uit de Groepsadministratie."""

    dependencies = [
        ("inschrijfbeheer", "0004_integreatregistrationseminarsession"),
    ]

    operations = [
        migrations.AddField(
            model_name="deelnemer",
            name="groep",
            field=models.CharField(null=True),
        ),
    ]
