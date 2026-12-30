from django.db import models


class RainReading(models.Model):
    rain_detected = models.BooleanField()
    sensor_value = models.PositiveSmallIntegerField(null=True, blank=True)
    led_on = models.BooleanField()
    buzzer_on = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ("-created_at", "-id")

    def __str__(self):
        state = "rain" if self.rain_detected else "dry"
        return f"{state} reading at {self.created_at:%Y-%m-%d %H:%M:%S}"
