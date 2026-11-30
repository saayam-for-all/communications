"""Persistence for meetings and their attendees."""
import psycopg2

import config


def get_db_connection():
    return psycopg2.connect(**config.db_config)


def save_meeting(meeting, attendee_emails):
    """Insert the meeting and its attendees in one transaction; return the meeting id."""
    conn = get_db_connection()
    try:
        # "with conn" commits on success and rolls back on error; it does not close.
        with conn, conn.cursor() as cur:
            cur.execute(
                f"""
                INSERT INTO {config.TABLE_MEETING}
                    (zoom_meeting_id, topic, join_url, start_url, password,
                     start_time, duration_minutes, host_user_id, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
                RETURNING id
                """,
                (
                    meeting["zoomMeetingId"],
                    meeting["topic"],
                    meeting["joinUrl"],
                    meeting["startUrl"],
                    meeting["password"],
                    meeting["startTime"],
                    meeting["durationMinutes"],
                    meeting["hostUserId"],
                ),
            )
            meeting_id = cur.fetchone()[0]
            cur.executemany(
                f"""
                INSERT INTO {config.TABLE_MEETING_ATTENDEE}
                    (meeting_id, user_email, created_at)
                VALUES (%s, %s, NOW())
                """,
                [(meeting_id, email) for email in attendee_emails],
            )
        return meeting_id
    finally:
        conn.close()
