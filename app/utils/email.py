import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from app.core.config import settings


def send_email(to_email: str, subject: str, body: str, cc_emails=None):
    try:
        msg = MIMEMultipart()
        msg["From"] = settings.SMTP_USER
        msg["To"] = to_email
        msg["Subject"] = subject

        if cc_emails:
            if isinstance(cc_emails, list):
                msg["Cc"] = ", ".join(cc_emails)
            else:
                msg["Cc"] = cc_emails

        # HTML email
        msg.attach(MIMEText(body, "html"))

        # =========================
        # SMTP CONNECTION
        # =========================
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:

            # Debug (optional)
            # server.set_debuglevel(1)

            if settings.SMTP_TLS:
                server.starttls()

            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)

            server.send_message(msg)

        print("Email sent successfully")

    except Exception as e:
        print("Email failed:", str(e))