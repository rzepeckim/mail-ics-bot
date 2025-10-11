import imaplib
import smtplib
import email
import re
import logging
from email.header import decode_header
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Dict, Optional

from config import EMAIL, PASSWORD

logger = logging.getLogger(__name__)


def get_unread_emails() -> List[Dict]:
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(EMAIL, PASSWORD)
        mail.select("INBOX")

        _, messages = mail.search(None, "UNSEEN")
        email_ids = messages[0].split()

        emails = []
        for email_id in email_ids:
            _, msg_data = mail.fetch(email_id, "(RFC822)")
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])

                    subject = _decode_header_text(msg["Subject"] or "")
                    sender = _decode_header_text(msg["From"] or "")
                    body = ""

                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain":
                                body = part.get_payload(decode=True).decode(errors="ignore")
                                break
                    else:
                        body = msg.get_payload(decode=True).decode(errors="ignore")

                    emails.append({
                        "id": email_id.decode(),
                        "subject": subject,
                        "sender": sender,
                        "body": body
                    })
                    logger.info(f"New email from: {sender}")

        mail.close()
        mail.logout()
        return emails
    except Exception as e:
        logger.error(f"❌ Error fetching emails: {e}")
        return []


def mark_as_read(email_id: str):

    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(EMAIL, PASSWORD)
        mail.select("INBOX")
        mail.store(email_id.encode(), '+FLAGS', r'\Seen')
        mail.close()
        mail.logout()
    except Exception as e:
        logger.error(f"❌ Error marking email as read: {e}")


def send_email(to: str, subject: str, body: str, ics_content: Optional[str] = None) -> bool:
    try:
        recipient_email = _extract_email_address(to)

        msg = MIMEMultipart()
        msg['From'] = EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain', 'utf-8'))

        if ics_content:
            attachment = MIMEBase('text', 'calendar')
            attachment.set_payload(ics_content.encode('utf-8'))
            encoders.encode_base64(attachment)
            attachment.add_header('Content-Disposition', 'attachment', filename='events.ics')
            msg.attach(attachment)

        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(EMAIL, PASSWORD)
            server.send_message(msg)

        logger.info(f"Reply sent to: {recipient_email}")
        return True
    except Exception as e:
        logger.error(f"❌ Error sending email: {e}")
        return False

# --- Helper Functions ---

def _extract_email_address(sender_string: str) -> str:
    match = re.search(r'<(.+?)>', sender_string)
    return match.group(1) if match else sender_string.strip()


def _decode_header_text(text: str) -> str:
    if not text:
        return ""
    if isinstance(text, bytes):
        text = text.decode(errors="ignore")

    decoded_parts = decode_header(text)
    result = ""
    for part, encoding in decoded_parts:
        try:
            if isinstance(part, bytes):
                result += part.decode(encoding or "utf-8", errors="ignore")
            else:
                result += part
        except (LookupError, AttributeError):
            result += str(part)
    return result