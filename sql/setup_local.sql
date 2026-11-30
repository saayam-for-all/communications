-- Local development only. Mirrors the Meeting and MeetingAttendee entities in the
-- volunteer service; shared databases are managed in the database repository.
CREATE SCHEMA IF NOT EXISTS virginia_dev_saayam_rdbms;

CREATE TABLE IF NOT EXISTS virginia_dev_saayam_rdbms.meeting (
    id               BIGSERIAL PRIMARY KEY,
    zoom_meeting_id  VARCHAR(255) NOT NULL,
    topic            VARCHAR(255) NOT NULL,
    join_url         TEXT NOT NULL,
    start_url        TEXT,
    password         VARCHAR(255),
    start_time       TIMESTAMP NOT NULL,
    duration_minutes INTEGER NOT NULL,
    host_user_id     VARCHAR(255) NOT NULL,
    created_at       TIMESTAMP,
    updated_at       TIMESTAMP
);

CREATE TABLE IF NOT EXISTS virginia_dev_saayam_rdbms.meeting_attendee (
    id         BIGSERIAL PRIMARY KEY,
    meeting_id BIGINT NOT NULL REFERENCES virginia_dev_saayam_rdbms.meeting (id),
    user_id    VARCHAR(255),
    user_email VARCHAR(255) NOT NULL,
    created_at TIMESTAMP
);
