from django.urls import path

from . import views


urlpatterns = [
    path("status/", views.status, name="rain-status"),
    path("readings/", views.create_reading, name="create-reading"),
]
