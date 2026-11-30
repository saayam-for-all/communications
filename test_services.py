from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest
import requests

import config
import db
import email_service
import zoom_client

START = datetime(2026, 12, 1, 15, 30)


def _response(body):
    response = MagicMock()
    response.json.return_value = body
    return response


@patch("zoom_client.requests.post")
def test_create_meeting_maps_zoom_fields(mock_post):
    mock_post.side_effect = [
        _response({"access_token": "t"}),
        _response({"id": 99, "join_url": "j", "start_url": "s"}),
    ]

    result = zoom_client.create_meeting("Topic", START, 30, "America/New_York")

    assert result == {"zoomMeetingId": "99", "joinUrl": "j", "startUrl": "s", "password": ""}
    assert mock_post.call_args.kwargs["json"]["start_time"] == "2026-12-01T15:30:00"


@patch("zoom_client.requests.post", side_effect=requests.Timeout)
def test_zoom_timeout_becomes_zoom_error(mock_post):
    with pytest.raises(zoom_client.ZoomError):
        zoom_client.create_meeting("Topic", START, 30, "America/New_York")


@patch("db.get_db_connection")
def test_save_meeting_inserts_attendees_and_closes(mock_connect):
    conn = mock_connect.return_value
    cur = conn.cursor.return_value.__enter__.return_value
    cur.fetchone.return_value = (5,)
    meeting = {
        key: "x"
        for key in (
            "zoomMeetingId", "topic", "joinUrl", "startUrl", "password",
            "startTime", "durationMinutes", "hostUserId",
        )
    }

    assert db.save_meeting(meeting, ["a@example.com"]) == 5

    assert cur.executemany.call_args[0][1] == [(5, "a@example.com")]
    conn.close.assert_called_once()


def test_invites_report_all_failed_without_smtp(monkeypatch):
    monkeypatch.setattr(config, "SMTP_HOST", None)

    failed = email_service.send_meeting_invites(
        ["a@example.com"], "T", "j", START, "America/New_York"
    )

    assert failed == ["a@example.com"]


@patch("email_service.smtplib.SMTP")
def test_invites_are_sent_individually(mock_smtp, monkeypatch):
    monkeypatch.setattr(config, "SMTP_HOST", "smtp.example.com")
    monkeypatch.setattr(config, "SMTP_FROM", "noreply@example.com")
    monkeypatch.setattr(config, "SMTP_USER", None)
    server = mock_smtp.return_value.__enter__.return_value

    failed = email_service.send_meeting_invites(
        ["a@example.com", "b@example.com"], "T", "j", START, "America/New_York"
    )

    assert failed == []
    recipients = [c.args[0]["To"] for c in server.send_message.call_args_list]
    assert recipients == ["a@example.com", "b@example.com"]
    server.starttls.assert_called_once()
