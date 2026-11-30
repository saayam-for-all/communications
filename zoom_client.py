"""Minimal Zoom Server-to-Server OAuth client."""
import requests

import config


class ZoomError(Exception):
    """Zoom could not be reached or rejected the request."""


def get_access_token():
    try:
        response = requests.post(
            config.ZOOM_OAUTH_TOKEN_URL,
            params={
                "grant_type": "account_credentials",
                "account_id": config.ZOOM_OAUTH_ACCOUNT_ID,
            },
            auth=(config.ZOOM_OAUTH_CLIENT_ID or "", config.ZOOM_OAUTH_CLIENT_SECRET or ""),
            timeout=config.ZOOM_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return response.json()["access_token"]
    except (requests.RequestException, KeyError, ValueError) as e:
        raise ZoomError(f"Zoom token request failed: {type(e).__name__}") from e


def create_meeting(topic, start_time, duration_minutes, timezone):
    """Create a scheduled meeting and return the fields Saayam stores."""
    token = get_access_token()
    payload = {
        "topic": topic,
        "type": 2,  # scheduled meeting
        "start_time": start_time.strftime("%Y-%m-%dT%H:%M:%S"),
        "duration": duration_minutes,
        "timezone": timezone,
        "settings": {
            "host_video": True,
            "participant_video": True,
            "join_before_host": False,
            "mute_upon_entry": True,
            "audio": "both",
        },
    }
    try:
        response = requests.post(
            f"{config.ZOOM_API_BASE_URL}/users/me/meetings",
            json=payload,
            headers={"Authorization": f"Bearer {token}"},
            timeout=config.ZOOM_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        body = response.json()
        return {
            "zoomMeetingId": str(body["id"]),
            "joinUrl": body["join_url"],
            "startUrl": body["start_url"],
            "password": body.get("password", ""),
        }
    except (requests.RequestException, KeyError, ValueError) as e:
        raise ZoomError(f"Zoom meeting request failed: {type(e).__name__}") from e
