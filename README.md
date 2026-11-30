# communications

Saayam communications microservice (email, text, voice and video). The first feature is scheduling Zoom meetings ([webapp#1161](https://github.com/saayam-for-all/webapp/issues/1161)).

It is a Flask app that runs on AWS Lambda behind API Gateway, laid out like the [spatial](https://github.com/saayam-for-all/spatial) service.

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Routes and request validation |
| `zoom_client.py` | Zoom Server-to-Server OAuth and meeting creation |
| `db.py` | Stores meetings and attendees (PostgreSQL) |
| `email_service.py` | Invite emails over SMTP |
| `config.py` | Settings and SAAYAM message codes |
| `lambda_function.py` | Lambda entry point (`lambda_function.lambda_handler`) |
| `sql/setup_local.sql` | Tables for local development |

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env            # fill in real values; never commit .env
psql -h localhost -U <user> -d <db> -f sql/setup_local.sql
python app.py
```

The Zoom app must be a Server-to-Server OAuth app with the `meeting:write:meeting:admin` scope.

## API

### `POST /meetings`

```json
{
  "topic": "Help request follow-up",
  "startTime": "2026-12-01T15:30:00",
  "durationMinutes": 30,
  "hostUserId": "<user id>",
  "attendeeEmails": ["volunteer@example.com"],
  "timezone": "America/New_York"
}
```

`timezone` is optional and defaults to `America/New_York`. The other fields match `CreateMeetingRequest` in the volunteer service.

| Status | Meaning |
|---|---|
| 201 | `{"message": ..., "data": {...}}`. `data.failedInvites` lists addresses that were not emailed |
| 400 | Invalid input (`SAAYAM-16001` to `16007`) |
| 502 | Zoom failed (`SAAYAM-16500`) |
| 500 | Meeting created in Zoom but not saved (`SAAYAM-16501`) |

The `SAAYAM-16xxx` range is proposed and needs confirmation.

## Tests

```bash
python -m pytest -v
```

Zoom, SMTP and the database are mocked.

## Security

- The service does **not** authenticate callers. Deploy it only behind an API Gateway authorizer, otherwise anyone can create meetings and send email.
- `hostUserId` is taken from the request body and not checked against the signed-in user.
- `data.startUrl` lets its holder start the meeting as host. Show it only to the host and do not log it.
- Keep Zoom, SMTP and database secrets out of the repository.

## Not done yet

- AWS deployment (Lambda, API Gateway, secrets from Parameter Store)
- Pointing the webapp at this service
- Deleting the Zoom meeting when saving it fails
