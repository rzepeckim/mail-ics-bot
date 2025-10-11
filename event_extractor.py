import json
import logging
import requests
from datetime import datetime
from typing import List, Dict

from config import GROQ_API_KEY

logger = logging.getLogger(__name__)


def extract_events_from_text(subject: str, body: str) -> List[Dict]:
    

    prompt = f"""
Analyze the following email and extract all events or meetings mentioned in it.  
Assume today's date is {datetime.now().strftime('%Y-%m-%d')} and use it as a reference to resolve relative dates like "tomorrow", "next Monday", or "in two weeks".

Subject: {subject}

Body:
{body}

Return ONLY a valid JSON object (no explanations, no extra text, no markdown).  
The JSON must strictly follow this structure:
{{
  "events": [
    {{
      "title": "The title should be very descriptive so that it is clear exactly what the event is.",
      "description": "summary or context extracted from the email",
      "start_date": "YYYY-MM-DD",
      "start_time": "HH:MM",
      "end_date": "YYYY-MM-DD",
      "end_time": "HH:MM",
      "location": "Event location",
      "categories": "Event category (e.g., meeting, conference, webinar, workshop, personal, etc.)",  
      "url": "If there is a meeting link, please include it here (link only)",
       "geo": {{
        "latitude": "If the location can be geocoded, include the latitude as a string",
        "longitude": "If the location can be geocoded, include the longitude as a string"
      }}
    }}
  ]
}}

Rules:
- If only a weekday is mentioned, infer the actual date based on today's date ({datetime.now().strftime('%Y-%m-%d')}).
- If the time is missing, set start_time = "09:00" and end_time = "10:00".
- If the end date is missing, use the same as start_date.
- If the location is missing, set "location": "".
- All dates must be in ISO 8601 format (YYYY-MM-DD).
- All times must be in 24-hour format (HH:MM).
- If there are no events found, return: {{"events": []}}.
- The JSON must be syntactically correct and ready for parsing (no trailing commas, no additional text). """


    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {
                        "role": "system",
                        "content": "Jesteś ekspertem od wyciągania dat i wydarzeń z tekstu. Odpowiadasz TYLKO JSONem."
                    },
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.3
            },
            timeout=30
        )
        
        if response.status_code != 200:
            logger.error(f"❌ Błąd Groq API: {response.status_code}")
            return []
        
        content = response.json()["choices"][0]["message"]["content"].strip()
        
        # Usuń markdown jeśli jest
        if content.startswith("```json"):
            content = content.split("```json")[1].split("```")[0].strip()
        elif content.startswith("```"):
            content = content.split("```")[1].split("```")[0].strip()
        
        data = json.loads(content)
        events = data.get("events", [])
        
        # Walidacja
        valid_events = []
        for event in events:
            if "title" in event and "start_date" in event and "start_time" in event:
                # Uzupełnij brakujące pola
                event.setdefault("end_date", event["start_date"])
                event.setdefault("end_time", "10:00")
                event.setdefault("description", "")
                event.setdefault("location", "")
                valid_events.append(event)
                logger.info(f"Wydarzenie: {valid_events}")
        
        return valid_events
        
    except Exception as e:
        logger.error(f"❌ Błąd ekstrakcji: {e}")
        return []