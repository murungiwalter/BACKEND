from django.urls import include, path


urlpatterns = [
    path("api/", include("rain_detector.urls")),
]
