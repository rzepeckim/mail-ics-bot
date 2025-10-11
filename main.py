import time
import logging
from typing import Dict, Set

# Import configuration and handlers
from config import EMAIL, CHECK_INTERVAL
from email_handler import get_unread_emails, mark_as_read, send_email
from event_extractor import extract_events_from_text
from ics_generator import generate_ics_content

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


def process_single_email(email_data: Dict):
    logger.info(f"Processing email with subject: \"{email_data['subject']}\"")

    # 1. Extract events using AI
    events = extract_events_from_text(email_data['subject'], email_data['body'])

    if not events:
        logger.info("No events found in the email.")
        # Send a "not found" reply
        error_body = """Hi there!

I couldn't find any actionable events in your message.
"""
        send_email(
            to=email_data['sender'],
            subject=f"Re: {email_data['subject']}",
            body=error_body
        )
        mark_as_read(email_data['id'])
        return

    # 2. Generate .ics file content
    ics_content = generate_ics_content(events)
    if not ics_content:
        logger.error("Failed to generate .ics content, even though events were found.")
        mark_as_read(email_data['id']) # Mark as read to avoid loop
        return

    # 3. Send the reply with the .ics attachment
    event_summary = "\n".join([f"• {e['title']} - {e['start_date']} at {e['start_time']}" for e in events])
    success_body = f"""

I found {len(events)} event(s) in your message.
Events found:
{event_summary}

---
"""
    is_sent = send_email(
        to=email_data['sender'],
        subject=f"mail-to-ics BOT: {email_data['subject']}",
        body=success_body,
        ics_content=ics_content
    )

    if is_sent:
        mark_as_read(email_data['id'])
        logger.info(f"Success: {email_data['sender']}.")


def main_loop():
    logger.info("=" * 50)
    processed_ids: Set[str] = set()

    while True:
        try:
            unread_emails = get_unread_emails()
            new_emails = [e for e in unread_emails if e["id"] not in processed_ids]

            if new_emails:
                logger.info(f"📬 Found {len(new_emails)} new email(s). Processing one by one.")
                for email_to_process in new_emails:
                    process_single_email(email_to_process)
                    processed_ids.add(email_to_process['id'])
            else:
                logger.info("No new mail. Waiting...")

            time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            logger.info("\n User interrupted. ")
            break
        except Exception as e:
            logger.critical(f"❌ An unexpected error occurred in the main loop: {e}", exc_info=True)
            logger.info("Restarting loop after a 30-second delay.")
            time.sleep(30)


if __name__ == "__main__":
    main_loop()