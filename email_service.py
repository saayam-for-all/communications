"""Meeting invite emails over SMTP."""
import smtplib
import ssl
from email.message import EmailMessage

import config


def build_invite(recipient, topic, join_url, start_time, timezone):
    message = EmailMessage()
    message["Subject"] = f"Saayam meeting invite: {topic}"
    message["From"] = config.SMTP_FROM
    message["To"] = recipient
    message.set_content(
        "You have been invited to a Saayam meeting.\n\n"
        f"Topic: {topic}\n"
        f"Starts: {start_time:%Y-%m-%d %H:%M} ({timezone})\n"
        f"Join: {join_url}\n"
    )
    return message


def send_meeting_invites(recipients, topic, join_url, start_time, timezone):
    """Send one email per recipient; return the addresses that could not be sent."""
    if not config.SMTP_HOST:
        return list(recipients)

    failed = []
    try:
        with smtplib.SMTP(
            config.SMTP_HOST, config.SMTP_PORT, timeout=config.SMTP_TIMEOUT_SECONDS
        ) as server:
            server.starttls(context=ssl.create_default_context())
            if config.SMTP_USER:
                server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            for recipient in recipients:
                try:
                    server.send_message(
                        build_invite(recipient, topic, join_url, start_time, timezone)
                    )
                except smtplib.SMTPException:
                    failed.append(recipient)
    except (smtplib.SMTPException, OSError) as e:
        print(f"SMTP connection failed: {type(e).__name__}")
        return list(recipients)
    return failed
