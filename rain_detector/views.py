import json

from django.conf import settings
from django.http import JsonResponse
from django.utils.crypto import constant_time_compare
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import RainReading


def _event_data(reading):
    return {
        "id": reading.id,
        "rain_detected": reading.rain_detected,
        "created_at": reading.created_at.isoformat(),
    }


@require_GET
def status(request):
    latest = RainReading.objects.first()
    if latest is None:
        return JsonResponse(
            {
                "rain_detected": False,
                "sensor_value": None,
                "led_on": False,
                "buzzer_on": False,
                "updated_at": None,
                "events": [],
            }
        )

    events = RainReading.objects.all()[:8]
    return JsonResponse(
        {
            "rain_detected": latest.rain_detected,
            "sensor_value": latest.sensor_value,
            "led_on": latest.led_on,
            "buzzer_on": latest.buzzer_on,
            "updated_at": latest.created_at.isoformat(),
            "events": [_event_data(reading) for reading in events],
        }
    )


def _validate_payload(payload):
    if not isinstance(payload, dict):
        return "The request body must be a JSON object."

    for field in ("rain_detected", "led_on", "buzzer_on"):
        if field not in payload or type(payload[field]) is not bool:
            return f"{field} must be a boolean."

    sensor_value = payload.get("sensor_value")
    if sensor_value is not None and (
        type(sensor_value) is not int or not 0 <= sensor_value <= 1023
    ):
        return "sensor_value must be an integer from 0 to 1023 or null."

    return None


@csrf_exempt
@require_POST
def create_reading(request):
    expected_token = settings.DEVICE_API_TOKEN
    if expected_token:
        supplied_token = request.headers.get("X-Device-Token", "")
        if not constant_time_compare(supplied_token, expected_token):
            return JsonResponse({"detail": "Invalid or missing device token."}, status=401)

    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"detail": "Request body must contain valid JSON."}, status=400)

    error = _validate_payload(payload)
    if error:
        return JsonResponse({"detail": error}, status=400)

    reading = RainReading.objects.create(
        rain_detected=payload["rain_detected"],
        sensor_value=payload.get("sensor_value"),
        led_on=payload["led_on"],
        buzzer_on=payload["buzzer_on"],
    )
    return JsonResponse(_event_data(reading), status=201)
