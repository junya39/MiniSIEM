from django.apps import apps
from django.urls import resolve, reverse


def test_phase_one_apps_are_installed():
    assert apps.get_app_config("logs").name == "logs"
    assert apps.get_app_config("alerts").name == "alerts"
    assert apps.get_app_config("rest_framework").name == "rest_framework"


def test_admin_root_is_registered():
    match = resolve("/admin/")

    assert match.namespace == "admin"


def test_admin_login_page_is_available(client):
    response = client.get(reverse("admin:login"))

    assert response.status_code == 200
    assert b"Log in" in response.content
