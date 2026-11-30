import re
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

load_dotenv()  # must run before config reads the environment

from flask import Flask, jsonify, request

import config
from db import save_meeting
from email_service import send_meeting_invites
from zoom_client import ZoomError, create_meeting

app = Flask(__name__)

EMAIL_PATTERN = re.compile(r"[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+")


def _error(message, status):
    return jsonify({config.KEY_ERROR: message}), status


def _parse_meeting_request(data):
    """Return (fields, None) when valid, otherwise (None, error message)."""
    if not isinstance(data, dict):
        return None, config.ERROR_INVALID_JSON

    topic = data.get("topic")
    if (
        not isinstance(topic, str)
        or not 1 <= len(topic.strip()) <= config.MAX_TOPIC_LENGTH
        or len(topic.strip().splitlines()) != 1
    ):
        return None, config.ERROR_INVALID_TOPIC

    try:
        start_time = datetime.fromisoformat(data.get("startTime"))
    except (TypeError, ValueError):
        return None, config.ERROR_INVALID_START_TIME
    # Local wall-clock time; the zone is given separately by "timezone".
    if start_time.tzinfo is not None or "T" not in data["startTime"]:
        return None, config.ERROR_INVALID_START_TIME

    duration = data.get("durationMinutes")
    if (
        not isinstance(duration, int)
        or isinstance(duration, bool)
        or not 1 <= duration <= config.MAX_DURATION_MINUTES
    ):
        return None, config.ERROR_INVALID_DURATION

    host_user_id = data.get("hostUserId")
    if not isinstance(host_user_id, str) or not host_user_id.strip():
        return None, config.ERROR_HOST_REQUIRED

    emails = data.get("attendeeEmails")
    if (
        not isinstance(emails, list)
        or not 1 <= len(emails) <= config.MAX_ATTENDEES
        or not all(isinstance(e, str) and EMAIL_PATTERN.fullmatch(e) for e in emails)
    ):
        return None, config.ERROR_INVALID_ATTENDEES

    timezone = data.get("timezone", config.DEFAULT_TIMEZONE)
    try:
        ZoneInfo(timezone)
    except Exception:  # ZoneInfo raises several types for bad input
        return None, config.ERROR_INVALID_TIMEZONE

    return {
        "topic": topic.strip(),
        "startTime": start_time,
        "durationMinutes": duration,
        "hostUserId": host_user_id.strip(),
        "attendeeEmails": list(dict.fromkeys(emails)),
        "timezone": timezone,
    }, None


@app.route("/meetings", methods=["POST"])
def schedule_meeting():
    """Create a Zoom meeting, store it, and email the invitees."""
    fields, error = _parse_meeting_request(request.get_json(silent=True))
    if error:
        return _error(error, 400)

    try:
        zoom = create_meeting(
            fields["topic"],
            fields["startTime"],
            fields["durationMinutes"],
            fields["timezone"],
        )
    except ZoomError as e:
        print(e)
        return _error(config.ERROR_ZOOM_FAILED, 502)

    meeting = {**fields, **zoom}
    try:
        meeting_id = save_meeting(meeting, fields["attendeeEmails"])
    except Exception as e:
        # Log the Zoom id (not the URLs, which carry tokens) so it can be cleaned up.
        print(f"Saving Zoom meeting {zoom['zoomMeetingId']} failed: {type(e).__name__}")
        return _error(config.ERROR_MEETING_SAVE_FAILED, 500)

    failed = send_meeting_invites(
        fields["attendeeEmails"],
        fields["topic"],
        zoom["joinUrl"],
        fields["startTime"],
        fields["timezone"],
    )

    return jsonify({
        config.KEY_MESSAGE: "Meeting scheduled",
        config.KEY_DATA: {
            **meeting,
            "id": meeting_id,
            "startTime": fields["startTime"].isoformat(),
            "failedInvites": failed,
        },
    }), 201


if __name__ == "__main__":
    app.run()
