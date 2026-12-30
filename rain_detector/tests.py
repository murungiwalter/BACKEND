import json

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import RainReading


class RainApiTests(TestCase):
    def test_status_allows_github_pages_origin(self):
        response = self.client.get(
            reverse("rain-status"),
            HTTP_ORIGIN="https://murungiwalter.github.io",
        )

        self.assertEqual(
            response.headers["Access-Control-Allow-Origin"],
            "https://murungiwalter.github.io",
        )

    def test_status_is_well_formed_when_no_readings_exist(self):
        response = self.client.get(reverse("rain-status"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "rain_detected": False,
                "sensor_value": None,
                "led_on": False,
                "buzzer_on": False,
                "updated_at": None,
                "events": [],
            },
        )

    def test_posted_reading_is_available_from_status(self):
        payload = {
            "rain_detected": True,
            "sensor_value": 284,
            "led_on": True,
            "buzzer_on": True,
        }
        response = self.client.post(
            reverse("create-reading"),
            data=json.dumps(payload),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(RainReading.objects.count(), 1)
        status_response = self.client.get(reverse("rain-status"))
        status_data = status_response.json()
        self.assertTrue(status_data["rain_detected"])
        self.assertEqual(status_data["sensor_value"], 284)
        self.assertTrue(status_data["led_on"])
        self.assertTrue(status_data["buzzer_on"])
        self.assertEqual(len(status_data["events"]), 1)

    def test_invalid_sensor_value_is_rejected(self):
        payload = {
            "rain_detected": False,
            "sensor_value": 1024,
            "led_on": False,
            "buzzer_on": False,
        }
        response = self.client.post(
            reverse("create-reading"),
            data=json.dumps(payload),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(RainReading.objects.count(), 0)

    @override_settings(DEVICE_API_TOKEN="test-device-token")
    def test_device_token_is_required_when_configured(self):
        payload = {
            "rain_detected": False,
            "sensor_value": 800,
            "led_on": False,
            "buzzer_on": False,
        }
        body = json.dumps(payload)
        denied = self.client.post(
            reverse("create-reading"), data=body, content_type="application/json"
        )
        accepted = self.client.post(
            reverse("create-reading"),
            data=body,
            content_type="application/json",
            HTTP_X_DEVICE_TOKEN="test-device-token",
        )

        self.assertEqual(denied.status_code, 401)
        self.assertEqual(accepted.status_code, 201)
