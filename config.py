import os

# --- Database ---
db_config = {
    "host": os.environ.get("DB_HOST"),
    "port": os.environ.get("DB_PORT", "5432"),
    "dbname": os.environ.get("DB_NAME"),
    "user": os.environ.get("DB_USER"),
    "password": os.environ.get("DB_PASSWORD"),
}
SCHEMA = os.environ.get("DB_SCHEMA", "virginia_dev_saayam_rdbms")

TABLE_MEETING = f"{SCHEMA}.meeting"
TABLE_MEETING_ATTENDEE = f"{SCHEMA}.meeting_attendee"

# --- Zoom (Server-to-Server OAuth) ---
ZOOM_API_BASE_URL = os.environ.get("ZOOM_API_BASE_URL", "https://api.zoom.us/v2")
ZOOM_OAUTH_TOKEN_URL = os.environ.get("ZOOM_OAUTH_TOKEN_URL", "https://zoom.us/oauth/token")
ZOOM_OAUTH_ACCOUNT_ID = os.environ.get("ZOOM_OAUTH_ACCOUNT_ID")
ZOOM_OAUTH_CLIENT_ID = os.environ.get("ZOOM_OAUTH_CLIENT_ID")
ZOOM_OAUTH_CLIENT_SECRET = os.environ.get("ZOOM_OAUTH_CLIENT_SECRET")
ZOOM_TIMEOUT_SECONDS = 10

# --- Email invites (SMTP) ---
SMTP_HOST = os.environ.get("SMTP_HOST")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD")
SMTP_FROM = os.environ.get("SMTP_FROM") or SMTP_USER
SMTP_TIMEOUT_SECONDS = 10

# --- API Gateway path prefixes stripped before Flask routing ---
API_PATH_PREFIXES = os.environ.get(
    "API_PATH_PREFIXES", "/dev/communications/v0.0.1,/v1/communications"
).split(",")

# --- Meeting limits ---
DEFAULT_TIMEZONE = "America/New_York"
MAX_TOPIC_LENGTH = 200
MAX_DURATION_MINUTES = 1440
MAX_ATTENDEES = 50

# --- API Response Keys ---
KEY_ERROR = "error"
KEY_MESSAGE = "message"
KEY_DATA = "data"

# --- SAAYAM ERROR CODES (Communications: proposed range 16000-16999) ---
ERROR_INVALID_JSON = (
    "SAAYAM-16001: Invalid data format. The request body must be a JSON object."
)
ERROR_INVALID_TOPIC = (
    "SAAYAM-16002: Invalid topic. 'topic' must be a single line of 1 to 200 characters."
)
ERROR_INVALID_START_TIME = (
    "SAAYAM-16003: Invalid start time. 'startTime' must look like 2026-12-01T15:30:00."
)
ERROR_INVALID_DURATION = (
    "SAAYAM-16004: Invalid duration. 'durationMinutes' must be a whole number from 1 to 1440."
)
ERROR_HOST_REQUIRED = "SAAYAM-16005: Host is required. Provide 'hostUserId'."
ERROR_INVALID_ATTENDEES = (
    "SAAYAM-16006: Invalid attendees. 'attendeeEmails' must list 1 to 50 email addresses."
)
ERROR_INVALID_TIMEZONE = (
    "SAAYAM-16007: Invalid timezone. Use an IANA name such as America/New_York."
)
ERROR_ZOOM_FAILED = "SAAYAM-16500: Failed to create the Zoom meeting."
ERROR_MEETING_SAVE_FAILED = "SAAYAM-16501: Failed to save the meeting."
