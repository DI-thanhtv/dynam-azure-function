from __future__ import annotations

import os
import smtplib
import time
from datetime import datetime
from email.header import Header
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email import encoders


def send_mail_to_customer(
    mail_to_adr: str,
    mail_subject: str,
    mail_body: str,
    mail_file_adr: str,
    *,
    smtp_host: str | None = None,
    smtp_port: int | None = None,
    smtp_user: str | None = None,
    smtp_password: str | None = None,
    smtp_use_tls: bool | None = None,
    from_addr: str | None = None,
    from_name: str | None = None,
    bcc_addr: str | None = None,
    sleep_ms: int = 3000,
    body_charset: str = "iso-2022-jp",
) -> bool:
    smtp_host = smtp_host or os.getenv("SMTP_HOST", "")
    smtp_port = (
        smtp_port if smtp_port is not None else int(os.getenv("SMTP_PORT", "25"))
    )
    smtp_user = smtp_user if smtp_user is not None else os.getenv("SMTP_USER")
    smtp_password = (
        smtp_password if smtp_password is not None else os.getenv("SMTP_PASSWORD")
    )
    smtp_use_tls = (
        smtp_use_tls
        if smtp_use_tls is not None
        else os.getenv("SMTP_USE_TLS", "").strip().lower()
        in ("1", "true", "yes", "y", "on")
    )

    from_addr = from_addr or os.getenv("MAIL_FROM_ADDR", "")
    from_name = from_name if from_name is not None else os.getenv("MAIL_FROM_NAME", "")
    bcc_addr = bcc_addr if bcc_addr is not None else os.getenv("MAIL_BCC_ADDR", "")

    if not smtp_host:
        raise ValueError("SMTP host is required (set SMTP_HOST)")
    if not from_addr:
        raise ValueError("From address is required (set MAIL_FROM_ADDR)")

    # throttling
    if sleep_ms > 0:
        time.sleep(sleep_ms / 1000.0)

    msg = MIMEMultipart()
    msg["From"] = (
        str(Header(from_name, body_charset)) + f" <{from_addr}>"
        if from_name
        else from_addr
    )
    msg["To"] = mail_to_adr

    # Subject = MailSubject & " " & Format(Now, "yyyyMMdd")
    subject_full = f"{mail_subject} {datetime.now().strftime('%Y%m%d')}".strip()
    msg["Subject"] = str(Header(subject_full, body_charset))

    if bcc_addr:
        msg["Bcc"] = bcc_addr

    msg.attach(MIMEText(mail_body, _charset=body_charset))

    if mail_file_adr:
        try:
            with open(mail_file_adr, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
            encoders.encode_base64(part)
            filename = os.path.basename(mail_file_adr)
            part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
            msg.attach(part)
        except Exception:
            return False

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as smtp:
            smtp.ehlo()
            if smtp_use_tls:
                smtp.starttls()
                smtp.ehlo()

            if smtp_user and smtp_password:
                smtp.login(smtp_user, smtp_password)

            recipients = [mail_to_adr]
            if bcc_addr:
                recipients.extend([a.strip() for a in bcc_addr.split(",") if a.strip()])

            smtp.sendmail(from_addr, recipients, msg.as_string())
        return True
    except Exception:
        return False
