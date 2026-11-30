from unittest.mock import patch

import pytest

from app import app
from zoom_client import ZoomError

ZOOM_RESULT = {
    "zoomMeetingId": "123",
    "joinUrl": "https://zoom.example/j/123",
    "startUrl": "https://zoom.example/s/123",
    "password": "pw",
}

VALID = {
    "topic": "Help request follow-up",
    "startTime": "2026-12-01T15:30:00",
    "durationMinutes": 30,
    "hostUserId": "user-1",
    "attendeeEmails": ["a@example.com", "b@example.com"],
}


@pytest.fixture
def client():
    with app.test_client() as client:
        yield client


@patch("app.send_meeting_invites", return_value=[])
@patch("app.save_meeting", return_value=7)
@patch("app.create_meeting", return_value=ZOOM_RESULT)
def test_schedule_meeting(mock_zoom, mock_save, mock_send, client):
    response = client.post("/meetings", json=VALID)

    assert response.status_code == 201
    data = response.get_json()["data"]
    assert data["id"] == 7
    assert data["joinUrl"] == ZOOM_RESULT["joinUrl"]
    assert data["timezone"] == "America/New_York"
    assert data["failedInvites"] == []
    mock_send.assert_called_once()


@pytest.mark.parametrize(
    "field,value,code",
    [
        ("topic", "", "16002"),
        ("topic", "a\r\nBcc: x@example.com", "16002"),
        ("startTime", "tomorrow", "16003"),
        ("startTime", "2026-12-01", "16003"),
        ("startTime", "2026-12-01T15:30:00Z", "16003"),
        ("durationMinutes", 0, "16004"),
        ("durationMinutes", True, "16004"),
        ("hostUserId", "  ", "16005"),
        ("attendeeEmails", [], "16006"),
        ("attendeeEmails", ["not-an-email"], "16006"),
        ("attendeeEmails", ["a@example.com\n"], "16006"),
        ("timezone", "Mars/Olympus", "16007"),
        ("timezone", 5, "16007"),
    ],
)
@patch("app.create_meeting")
def test_invalid_input_never_reaches_zoom(mock_zoom, client, field, value, code):
    response = client.post("/meetings", json={**VALID, field: value})

    assert response.status_code == 400
    assert f"SAAYAM-{code}" in response.get_json()["error"]
    mock_zoom.assert_not_called()


def test_invalid_json(client):
    response = client.post("/meetings", data="nope", content_type="application/json")

    assert response.status_code == 400
    assert "SAAYAM-16001" in response.get_json()["error"]


@patch("app.save_meeting")
@patch("app.create_meeting", side_effect=ZoomError("boom"))
def test_zoom_failure_saves_nothing(mock_zoom, mock_save, client):
    response = client.post("/meetings", json=VALID)

    assert response.status_code == 502
    mock_save.assert_not_called()


@patch("app.send_meeting_invites")
@patch("app.save_meeting", side_effect=RuntimeError("db down"))
@patch("app.create_meeting", return_value=ZOOM_RESULT)
def test_save_failure_sends_no_invites(mock_zoom, mock_save, mock_send, client, capsys):
    response = client.post("/meetings", json=VALID)

    assert response.status_code == 500
    mock_send.assert_not_called()
    assert ZOOM_RESULT["startUrl"] not in capsys.readouterr().out


def test_lambda_strips_gateway_prefix():
    import lambda_function

    with patch("lambda_function.serverless_wsgi.handle_request") as handle:
        lambda_function.lambda_handler({"path": "/v1/communications/meetings"}, None)

    assert handle.call_args[0][1]["path"] == "/meetings"
