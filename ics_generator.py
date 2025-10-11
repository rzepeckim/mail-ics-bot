# src/ics_generator.py


import logging
from datetime import datetime
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


def generate_ics_content(events: List[Dict]) -> Optional[str]:
    if not events:
        return None

    ics_lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Mail ICS Bot - Michal Rzepecki//EN",
        "CALSCALE:GREGORIAN"
    ]

    for event in events:
        try:
            start_dt = datetime.strptime(f"{event['start_date']} {event['start_time']}", "%Y-%m-%d %H:%M")
            end_dt = datetime.strptime(f"{event['end_date']} {event['end_time']}", "%Y-%m-%d %H:%M")

            start_str = start_dt.strftime("%Y%m%dT%H%M%S")
            end_str = end_dt.strftime("%Y%m%dT%H%M%S")
            now_str = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
            uid = f"{now_str}-{hash(event['title'])}@mail-ics-bot.com"

            ics_lines.extend([
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{now_str}",
            f"DTSTART:{start_str}",
            f"DTEND:{end_str}",
            f"SUMMARY:{_escape_text(event['title'])}",
            f"DESCRIPTION:{_escape_text(event['description'])}",
            f"LOCATION:{_escape_text(event['location'])}",
            f"CATEGORIES:{_escape_text(event['categories'])}",
            f"URL:{_escape_text(event['url'])}",
            f"GEO:{event['geo'].get('latitude','')};{event['geo'].get('longitude','')}",
            "STATUS:CONFIRMED",
            "END:VEVENT"
        ])
        except (ValueError, KeyError) as e:
            logger.error(f"Skipping malformed event due to error: {e} - Event data: {event}")
            continue

    ics_lines.append("END:VCALENDAR")

    logger.info(f"Generated .ics content with {len(events)} events.")
    return "\r\n".join(ics_lines)


def _escape_text(text: str) -> str:
    return str(text).replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")