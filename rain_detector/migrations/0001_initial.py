from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="RainReading",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("rain_detected", models.BooleanField()),
                ("sensor_value", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("led_on", models.BooleanField()),
                ("buzzer_on", models.BooleanField()),
                ("created_at", models.DateTimeField(db_index=True, auto_now_add=True)),
            ],
            options={"ordering": ("-created_at", "-id")},
        ),
    ]
